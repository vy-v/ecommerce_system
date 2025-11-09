import unittest
from unittest.mock import MagicMock, patch, call
from decimal import Decimal

from domain.value_objects.money import Money
from domain.value_objects.weight import Weight 
from domain.models.order_item import OrderItem
from domain.models.product import Product
from domain.models.customer import Customer
from domain.enums.shipping_method import ShippingMethod

from services.pricing.strategies.promotion_discount import PromotionDiscount
from services.pricing.strategies.bulk_discount import BulkDiscount
from services.pricing.strategies.loyalty_discount import LoyaltyDiscount
from services.pricing.strategies.membership_discount import MembershipDiscount
from services.tax_service import TaxService
from services.shipping_service import ShippingService

from services.pricing.pricing_service import PricingService


class TestPricingService(unittest.TestCase):

    def setUp(self):
        self.mock_promo_discount = MagicMock(spec=PromotionDiscount)
        self.mock_bulk_discount = MagicMock(spec=BulkDiscount)
        self.mock_loyalty_discount = MagicMock(spec=LoyaltyDiscount)
        self.mock_membership_discount = MagicMock(spec=MembershipDiscount)
        self.mock_tax_service = MagicMock(spec=TaxService)
        self.mock_shipping_service = MagicMock(spec=ShippingService)
        
        self.service = PricingService(
            promo_discount=self.mock_promo_discount,
            bulk_discount=self.mock_bulk_discount,
            loyalty_discount=self.mock_loyalty_discount,
            membership_discount=self.mock_membership_discount,
            tax_service=self.mock_tax_service,
            shipping_service=self.mock_shipping_service,
        )
        
        self.mock_customer = MagicMock(spec=Customer)
        
        mock_product_1 = MagicMock(
            spec=Product, 
            price=MagicMock(spec=Money, amount=Decimal("10.00")),
            weight=MagicMock(spec=Weight, kilograms=1)
        )
        mock_product_2 = MagicMock(
            spec=Product, 
            price=MagicMock(spec=Money, amount=Decimal("20.00")),
            weight=MagicMock(spec=Weight, kilograms=1.5)
        )
        self.mock_products_dict = {1: mock_product_1, 2: mock_product_2}

        self.mock_item_1 = MagicMock(spec=OrderItem, product_id=1, quantity=2)
        self.mock_item_2 = MagicMock(spec=OrderItem, product_id=2, quantity=1)

        self.mock_order_items = [self.mock_item_1, self.mock_item_2]

    @patch('services.pricing.pricing_service.Weight')
    @patch('services.pricing.pricing_service.PromotionCode')
    @patch('services.pricing.pricing_service.Money')
    def test_calculate_final_price(
        self, mock_Money, mock_PromotionCode, mock_Weight
    ):
        """Test the full orchestration of the pricing pipeline."""
        mock_total_subtotal = MagicMock(spec=Money, name="Subtotal")
        mock_total_post_promo = MagicMock(spec=Money, name="PostPromo")
        mock_total_post_bulk = MagicMock(spec=Money, name="PostBulk")
        mock_total_post_loyalty = MagicMock(spec=Money, name="PostLoyalty")
        mock_total_final_subtotal = MagicMock(spec=Money, name="FinalSubtotal")
        
        mock_shipping_cost = MagicMock(spec=Money, name="ShippingCost")
        mock_tax = MagicMock(spec=Money, name="Tax")
        
        mock_final_total_plus_shipping = MagicMock(spec=Money, name="SubtotalPlusShipping")
        mock_final_total = MagicMock(spec=Money, name="FinalTotal")
        
        mock_total_final_subtotal.__add__ = MagicMock(return_value=mock_final_total_plus_shipping)
        
        mock_final_total_plus_shipping.__add__ = MagicMock(return_value=mock_final_total)
        
        mock_Money.return_value = mock_total_subtotal
        mock_promo_code_obj = MagicMock()
        mock_PromotionCode.return_value = mock_promo_code_obj
        mock_weight_obj = MagicMock()
        mock_Weight.return_value = mock_weight_obj

        self.mock_promo_discount.apply_discount.return_value = mock_total_post_promo
        self.mock_bulk_discount.apply_discount.return_value = mock_total_post_bulk
        self.mock_loyalty_discount.apply_discount.return_value = mock_total_post_loyalty
        self.mock_membership_discount.apply_discount.return_value = mock_total_final_subtotal
        
        self.mock_shipping_service.calculate_cost.return_value = mock_shipping_cost
        self.mock_tax_service.calculate_tax.return_value = mock_tax

        result = self.service.calculate_final_price(
            customer=self.mock_customer,
            order_items=self.mock_order_items,
            products=self.mock_products_dict,
            promotion_code="PROMO10",
            shipping_method=ShippingMethod.STANDARD
        )
        mock_Money.assert_called_once()
        
        mock_PromotionCode.assert_called_once_with("PROMO10")
        self.mock_promo_discount.apply_discount.assert_called_once_with(
            mock_total_subtotal,
            promotion_code=mock_promo_code_obj,
            order_items=self.mock_order_items,
            products=self.mock_products_dict,
        )
        
        self.mock_bulk_discount.apply_discount.assert_called_once_with(
            mock_total_post_promo, order_items=self.mock_order_items, products=self.mock_products_dict
        )
        self.mock_loyalty_discount.apply_discount.assert_called_once_with(
            mock_total_post_bulk, customer=self.mock_customer
        )
        self.mock_membership_discount.apply_discount.assert_called_once_with(
            mock_total_post_loyalty, customer=self.mock_customer
        )
        
        mock_Weight.assert_called_once()
        
        self.mock_shipping_service.calculate_cost.assert_called_once_with(
            subtotal=mock_total_final_subtotal,
            total_weight=mock_weight_obj,
            method=ShippingMethod.STANDARD,
            customer=self.mock_customer
        )
        self.mock_tax_service.calculate_tax.assert_called_once_with(
            self.mock_customer, mock_total_final_subtotal
        )
        
        mock_total_final_subtotal.__add__.assert_called_once_with(mock_shipping_cost)
        mock_final_total_plus_shipping.__add__.assert_called_once_with(mock_tax)
        
        expected_result = {
            "subtotal": mock_total_final_subtotal,
            "shipping_cost": mock_shipping_cost,
            "tax": mock_tax,
            "total_price": mock_final_total,
        }
        self.assertEqual(result, expected_result)

    @patch('services.pricing.pricing_service.Money')
    def test_subtotal_calculation_none(self, mock_Money):
        expected_subtotal_decimal = Decimal("40.00")
        
        self.mock_promo_discount.apply_discount.return_value = MagicMock(spec=Money)
        self.mock_bulk_discount.apply_discount.return_value = MagicMock(spec=Money)
        self.mock_loyalty_discount.apply_discount.return_value = MagicMock(spec=Money)
        self.mock_membership_discount.apply_discount.return_value = MagicMock(spec=Money)
        self.mock_shipping_service.calculate_cost.return_value = MagicMock(spec=Money)
        self.mock_tax_service.calculate_tax.return_value = MagicMock(spec=Money)
        MagicMock(spec=Money).__add__.return_value = MagicMock(spec=Money)
        
        self.service.calculate_final_price(
            customer=self.mock_customer,
            order_items=self.mock_order_items,
            products=self.mock_products_dict,
            shipping_method=ShippingMethod.STANDARD
        )
        mock_Money.assert_called_once_with(expected_subtotal_decimal)

    def test_base_total(self):
                
        mock_base_total = MagicMock(spec=Money, name="BaseTotal")
        mock_base_total.__add__.return_value = MagicMock(spec=Money)
        
        self.mock_promo_discount.apply_discount.return_value = mock_base_total
        self.mock_bulk_discount.apply_discount.return_value = mock_base_total
        self.mock_loyalty_discount.apply_discount.return_value = mock_base_total
        self.mock_membership_discount.apply_discount.return_value = mock_base_total
        self.mock_shipping_service.calculate_cost.return_value = MagicMock(spec=Money)
        self.mock_tax_service.calculate_tax.return_value = MagicMock(spec=Money)
        
        self.service.calculate_final_price(
            customer=self.mock_customer,
            order_items=self.mock_order_items,
            products=self.mock_products_dict,
            shipping_method=ShippingMethod.STANDARD,
            base_total=mock_base_total, 
            promotion_code="PROMO"
        )
        
        self.mock_promo_discount.apply_discount.assert_called_once()
        self.assertEqual(
            self.mock_promo_discount.apply_discount.call_args[0][0], 
            mock_base_total
        )

    @patch('services.pricing.pricing_service.PromotionCode')
    def test_promotion_code(self, mock_PromotionCode):
        
        mock_subtotal = MagicMock(spec=Money, name="Subtotal")
        mock_subtotal.__add__.return_value = MagicMock(spec=Money) 
        
        with patch('services.pricing.pricing_service.Money', return_value=mock_subtotal):
            self.mock_bulk_discount.apply_discount.return_value = mock_subtotal
            self.mock_loyalty_discount.apply_discount.return_value = mock_subtotal
            self.mock_membership_discount.apply_discount.return_value = mock_subtotal
            self.mock_shipping_service.calculate_cost.return_value = MagicMock(spec=Money)
            self.mock_tax_service.calculate_tax.return_value = MagicMock(spec=Money)

            self.service.calculate_final_price(
                customer=self.mock_customer,
                order_items=self.mock_order_items,
                products=self.mock_products_dict,
                shipping_method=ShippingMethod.STANDARD,
                promotion_code=None
            )
        
        mock_PromotionCode.assert_not_called()
        self.mock_promo_discount.apply_discount.assert_not_called()
        
        self.mock_bulk_discount.apply_discount.assert_called_once_with(
            mock_subtotal, order_items=self.mock_order_items, products=self.mock_products_dict
        )

      
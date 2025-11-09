import unittest
from unittest.mock import MagicMock, patch, call
import datetime

from domain.value_objects.money import Money
from domain.value_objects.promotion_code import PromotionCode
from domain.value_objects.category import Category
from domain.value_objects.discount import Discount
from domain.models.promotion import Promotion
from domain.models.order_item import OrderItem
from domain.models.product import Product
from services.pricing.strategies.promotion_discount import PromotionDiscount


class TestPromotionDiscount(unittest.TestCase):

    def setUp(self):
        self.strategy = PromotionDiscount()
        self.mock_base_total = MagicMock(spec=Money)
        self.mock_discounted_total = MagicMock(spec=Money)
        self.mock_promo_code = MagicMock(spec=PromotionCode, value="SALE10")
        self.mock_promotion = MagicMock(spec=Promotion)
        
        self.mock_category = MagicMock(spec=Category)
        self.mock_product = MagicMock(
            spec=Product, product_id=1, category=self.mock_category
        )
        self.mock_item = MagicMock(spec=OrderItem, product_id=1)
        self.mock_products_dict = {1: self.mock_product}
        self.mock_order_items = [self.mock_item]
        self.strategy._PromotionDiscount__promotions["SALE10"] = self.mock_promotion

    @patch('services.pricing.strategies.promotion_discount.Promotion')
    @patch('services.pricing.strategies.promotion_discount.Category')
    @patch('services.pricing.strategies.promotion_discount.Money')
    @patch('services.pricing.strategies.promotion_discount.Discount')
    @patch('services.pricing.strategies.promotion_discount.PromotionCode')
    def test_add_promotion(
        self, mock_PromotionCode, mock_Discount, mock_Money, mock_Category, mock_Promotion
    ):
        strategy = PromotionDiscount()
        
        mock_code_obj = MagicMock(spec=PromotionCode, value="TESTCODE")
        mock_discount_obj = MagicMock(spec=Discount)
        mock_money_obj = MagicMock(spec=Money)
        mock_category_obj = MagicMock(spec=Category)
        mock_promo_obj = MagicMock(spec=Promotion)
        
        mock_PromotionCode.return_value = mock_code_obj
        mock_Discount.return_value = mock_discount_obj
        mock_Money.return_value = mock_money_obj
        mock_Category.return_value = mock_category_obj
        mock_Promotion.return_value = mock_promo_obj
        
        expires_at = datetime.datetime(2025, 12, 31)

        strategy.add_promotion(
            code="TESTCODE",
            percentage=10,
            min_purchase=50.0,
            expires_at=expires_at,
            category_name="Electronics"
        )

        mock_PromotionCode.assert_called_once_with("TESTCODE")
        mock_Discount.assert_called_once_with(10)
        mock_Money.assert_called_once_with(50.0)
        mock_Category.assert_called_once_with("Electronics")
        
        mock_Promotion.assert_called_once_with(
            1,
            mock_code_obj,
            mock_discount_obj,
            mock_money_obj,
            expires_at.date(),
            mock_category_obj
        )
        
        self.assertEqual(strategy._PromotionDiscount__promotions["TESTCODE"], mock_promo_obj)

    def test_remove_promotion(self):
        self.assertIn("SALE10", self.strategy._PromotionDiscount__promotions)
        self.strategy.remove_promotion("SALE10")
        self.assertNotIn("SALE10", self.strategy._PromotionDiscount__promotions)
        
        try:
            self.strategy.remove_promotion("BADCODE")
        except KeyError:
            self.fail("remove_promotion raised KeyError for a non-existent code.")

    def test_list_promotions(self):        
        result = self.strategy.list_promotions()
        self.assertEqual(result, [self.mock_promotion])

    def test_valid_apply_discount(self):
        self.mock_promotion.is_valid.return_value = True
        self.mock_promotion.apply.return_value = self.mock_discounted_total
        result = self.strategy.apply_discount(
            self.mock_base_total,
            promotion_code=self.mock_promo_code,
            order_items=self.mock_order_items,
            products=self.mock_products_dict
        )
        self.mock_promotion.is_valid.assert_called_once_with(
            self.mock_base_total, self.mock_product.category
        )
        
        self.mock_promotion.increment_usage.assert_called_once()
        self.mock_promotion.apply.assert_called_once_with(self.mock_base_total)
        self.assertEqual(result, self.mock_discounted_total)

    def test_apply_discount_no_code(self):        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            promotion_code=None,  
            order_items=self.mock_order_items,
            products=self.mock_products_dict
        )
        
        self.assertEqual(result, self.mock_base_total)
        self.mock_promotion.is_valid.assert_not_called()

    def test_apply_discount_invalid_code(self):        
        invalid_code = MagicMock(spec=PromotionCode, value="BADCODE")
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            promotion_code=invalid_code,
            order_items=self.mock_order_items,
            products=self.mock_products_dict
        )
        
        self.assertEqual(result, self.mock_base_total)
        self.mock_promotion.is_valid.assert_not_called()

    def test_apply_discount_no_applicable_items(self):
        self.mock_promotion.is_valid.return_value = False
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            promotion_code=self.mock_promo_code,
            order_items=self.mock_order_items,
            products=self.mock_products_dict
        )
        
        self.assertEqual(result, self.mock_base_total)
        self.mock_promotion.is_valid.assert_called_once_with(
            self.mock_base_total, self.mock_product.category
        )
        
        self.mock_promotion.increment_usage.assert_not_called()
        self.mock_promotion.apply.assert_not_called()

    def test_apply_discount_missing_product(self):
        mock_item_missing = MagicMock(spec=OrderItem, product_id=99)
        
        order_items = [mock_item_missing, self.mock_item]
        self.mock_promotion.is_valid.return_value = True
        self.mock_promotion.apply.return_value = self.mock_discounted_total
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            promotion_code=self.mock_promo_code,
            order_items=order_items,
            products=self.mock_products_dict
        )
        self.mock_promotion.is_valid.assert_called_once_with(
            self.mock_base_total, self.mock_product.category
        )
        
        self.mock_promotion.apply.assert_called_once()
        self.assertEqual(result, self.mock_discounted_total)


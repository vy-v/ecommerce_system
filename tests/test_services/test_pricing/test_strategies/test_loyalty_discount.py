import unittest
from unittest.mock import MagicMock, patch
from decimal import Decimal

from domain.value_objects.money import Money
from domain.models.customer import Customer 
from services.pricing.strategies.loyalty_discount import LoyaltyDiscount


@patch('services.pricing.strategies.loyalty_discount.Money')
@patch('services.pricing.strategies.loyalty_discount.Discount')
class TestLoyaltyDiscount(unittest.TestCase):

    def setUp(self):
        self.strategy = LoyaltyDiscount()
        self.mock_base_total = MagicMock(
            spec=Money, amount=Decimal("100.00"), currency="USD"
        )
        self.mock_customer = MagicMock(spec=Customer)
        self.mock_final_money = MagicMock(spec=Money)

        self.mock_max_discount_amount = MagicMock(
            spec=Money, amount=Decimal("10.00")
        )

    def test_no_discount_no_customer(self, mock_Discount, mock_Money):        
        result = self.strategy.apply_discount(self.mock_base_total)
        self.assertEqual(result, self.mock_base_total)
        mock_Discount.assert_not_called()
        mock_Money.assert_not_called()

    def test_no_discount_below_minimum(self, mock_Discount, mock_Money):
        self.mock_customer.loyalty_points = 99 
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer
        )
        
        self.assertEqual(result, self.mock_base_total)
        mock_Discount.assert_not_called()
        mock_Money.assert_not_called()

    def test_no_discount_no_points(self, mock_Discount, mock_Money):
        mock_customer_no_points = MagicMock(spec=Customer)
        del mock_customer_no_points.loyalty_points 
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=mock_customer_no_points
        )
        
        self.assertEqual(result, self.mock_base_total)
        mock_Discount.assert_not_called()
        mock_Money.assert_not_called()

    def test_discount_limited_points(self, mock_Discount, mock_Money):
        mock_Discount.return_value.calculate_amount.return_value = self.mock_max_discount_amount
        mock_Money.return_value = self.mock_final_money
        self.mock_customer.loyalty_points = 500
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer
        )

        mock_Money.assert_called_once_with(Decimal("95.00"), "USD")
        self.assertEqual(result, self.mock_final_money)
        self.assertEqual(self.mock_customer.loyalty_points, 0)

    def test_discount_limited_max_percentage(self, mock_Discount, mock_Money):
        mock_Discount.return_value.calculate_amount.return_value = self.mock_max_discount_amount
        mock_Money.return_value = self.mock_final_money
        self.mock_customer.loyalty_points = 5000
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer
        )
        
        mock_Money.assert_called_once_with(Decimal("90.00"), "USD")
        self.assertEqual(result, self.mock_final_money)
        self.assertEqual(self.mock_customer.loyalty_points, 4000)

    def test_custom_strategy(self, mock_Discount, mock_Money):
        custom_strategy = LoyaltyDiscount(
            min_points=50, max_percentage=20.0, point_value=0.1
        )
        
        mock_max_discount = MagicMock(spec=Money, amount=Decimal("20.00"))
        mock_Discount.return_value.calculate_amount.return_value = mock_max_discount
        mock_Money.return_value = self.mock_final_money

        self.mock_customer.loyalty_points = 100
        result = custom_strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer
        )
        
        mock_Discount.assert_called_once_with(20.0)
        
        mock_Money.assert_called_once_with(Decimal("90.00"), "USD")
        self.assertEqual(result, self.mock_final_money)
        self.assertEqual(self.mock_customer.loyalty_points, 0)

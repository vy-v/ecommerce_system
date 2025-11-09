import unittest
from unittest.mock import MagicMock, patch

from domain.value_objects.money import Money
from domain.enums.membership_tier import MembershipTier
from domain.models.customer import Customer 

from services.pricing.strategies.membership_discount import MembershipDiscount


@patch('services.pricing.strategies.membership_discount.Discount')
class TestMembershipDiscount(unittest.TestCase):

    def setUp(self):
        self.strategy = MembershipDiscount()
        self.mock_base_total = MagicMock(spec=Money)
        self.mock_discounted_total = MagicMock(spec=Money)
        self.mock_customer_gold = MagicMock(
            spec=Customer, membership_tier=MembershipTier.GOLD
        )
        self.mock_customer_silver = MagicMock(
            spec=Customer, membership_tier=MembershipTier.SILVER
        )
        self.mock_customer_bronze = MagicMock(
            spec=Customer, membership_tier=MembershipTier.BRONZE
        )
        self.mock_customer_standard = MagicMock(
            spec=Customer, membership_tier=MembershipTier.STANDARD
        )
        
        self.mock_customer_no_tier = MagicMock(spec=Customer)
        del self.mock_customer_no_tier.membership_tier

    def test_gold_discount(self, mock_Discount):
        mock_Discount.return_value.apply.return_value = self.mock_discounted_total
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer_gold
        )
        mock_Discount.assert_called_once_with(15.0)
        mock_Discount.return_value.apply.assert_called_once_with(self.mock_base_total)
        
        self.assertEqual(result, self.mock_discounted_total)

    def test_silver_discount(self, mock_Discount):
        mock_Discount.return_value.apply.return_value = self.mock_discounted_total
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer_silver
        )
        
        mock_Discount.assert_called_once_with(7.0)
        self.assertEqual(result, self.mock_discounted_total)

    def test_bronze_discount(self, mock_Discount):        
        mock_Discount.return_value.apply.return_value = self.mock_discounted_total
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer_bronze
        )
        
        mock_Discount.assert_called_once_with(3.0)
        self.assertEqual(result, self.mock_discounted_total)

    def test_no_discount_standard(self, mock_Discount):
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer_standard
        )
        mock_Discount.assert_not_called()
        
        self.assertEqual(result, self.mock_base_total)

    def test_no_discount_no_customer(self, mock_Discount):
        result = self.strategy.apply_discount(self.mock_base_total)
        
        mock_Discount.assert_not_called()
        self.assertEqual(result, self.mock_base_total)

    def test_no_discount_no_tier(self, mock_Discount):        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            customer=self.mock_customer_no_tier
        )
        
        mock_Discount.assert_not_called()
        self.assertEqual(result, self.mock_base_total)

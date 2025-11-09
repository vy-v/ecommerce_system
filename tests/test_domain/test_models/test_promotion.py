import unittest
from unittest.mock import MagicMock, patch
from datetime import date, timedelta
from decimal import Decimal
from domain.value_objects.discount import Discount
from domain.value_objects.promotion_code import PromotionCode
from domain.value_objects.category import Category
from domain.value_objects.money import Money
from domain.models.promotion import Promotion


class TestPromotion(unittest.TestCase):

    def setUp(self):
        self.mock_promo_code = MagicMock(spec=PromotionCode)
        self.mock_promo_code.value = "SUMMER10"

        self.mock_discount = MagicMock(spec=Discount)
        self.mock_discount.percentage = Decimal("10")
        self.mock_discount.apply.return_value = MagicMock(spec=Money)
        self.mock_min_purchase = MagicMock(spec=Money)
        self.mock_min_purchase.amount = Decimal("50.00")
        self.mock_promo_category = MagicMock(spec=Category)
        self.mock_promo_category.name = "Electronics"
        self.mock_promo_category.__eq__.side_effect = lambda other: \
            isinstance(other, Category) and other.name == "Electronics"
        self.mock_all_category = MagicMock(spec=Category)
        self.mock_all_category.name = "all"
        self.mock_other_category = MagicMock(spec=Category)
        self.mock_other_category.name = "Books"
        self.mock_other_category.__eq__.side_effect = lambda other: \
            isinstance(other, Category) and other.name == "Books"
        self.valid_subtotal = MagicMock(spec=Money)
        self.valid_subtotal.amount = Decimal("100.00")
        self.invalid_subtotal = MagicMock(spec=Money)
        self.invalid_subtotal.amount = Decimal("49.99")
        self.today = date.today()
        self.valid_date = self.today + timedelta(days=5)
        self.expired_date = self.today - timedelta(days=1)

        self.promotion = Promotion(
            promo_id=1,
            code=self.mock_promo_code,
            discount=self.mock_discount,
            min_purchase=self.mock_min_purchase,
            valid_until=self.valid_date,
            category=self.mock_promo_category
        )

    def test_valid_promotion(self):
        self.assertEqual(self.promotion.promotion_id, 1)
        self.assertEqual(self.promotion.code, self.mock_promo_code)
        self.assertEqual(self.promotion.discount, self.mock_discount)
        self.assertEqual(self.promotion.valid_until, self.valid_date)
        
        self.assertIn("used=0", repr(self.promotion))

    @patch('domain.models.promotion.date')
    def test_is_valid_success(self, mock_date):
        mock_date.today.return_value = self.today
        is_valid = self.promotion.is_valid(self.valid_subtotal, self.mock_promo_category)
        self.assertTrue(is_valid)
        mock_date.today.assert_called_once()

    @patch('domain.models.promotion.date')
    def test_is_valid_failure_expired(self, mock_date):
        mock_date.today.return_value = self.valid_date + timedelta(days=1)
        
        is_valid = self.promotion.is_valid(self.valid_subtotal, self.mock_promo_category)
        self.assertFalse(is_valid)

    @patch('domain.models.promotion.date')
    def test_is_valid_min_purchase(self, mock_date):
        mock_date.today.return_value = self.today
        
        is_valid = self.promotion.is_valid(self.invalid_subtotal, self.mock_promo_category)
        self.assertFalse(is_valid)

    @patch('domain.models.promotion.date')
    def test_is_valid_wrong_category(self, mock_date):
        mock_date.today.return_value = self.today
        is_valid = self.promotion.is_valid(self.valid_subtotal, self.mock_other_category)
        self.assertFalse(is_valid)

    @patch('domain.models.promotion.date')
    def test_is_valid_all_category(self, mock_date):
        mock_date.today.return_value = self.today
        
        all_promo = Promotion(
            promo_id=2,
            code=self.mock_promo_code,
            discount=self.mock_discount,
            min_purchase=self.mock_min_purchase,
            valid_until=self.valid_date,
            category=self.mock_all_category
        )
        
        is_valid = all_promo.is_valid(self.valid_subtotal, self.mock_other_category)
        self.assertTrue(is_valid)
        
        is_valid = all_promo.is_valid(self.valid_subtotal, self.mock_promo_category)
        self.assertTrue(is_valid)

    def test_apply_delegates_to_discount_object(self):
        subtotal = MagicMock(spec=Money)
        expected_result = self.mock_discount.apply.return_value
        result = self.promotion.apply(subtotal)
        self.mock_discount.apply.assert_called_once_with(subtotal)
        
        self.assertEqual(result, expected_result)

    def test_increment_usage(self):
        self.assertIn("used=0", repr(self.promotion))
        
        self.promotion.increment_usage()
        self.assertIn("used=1", repr(self.promotion))
        
        self.promotion.increment_usage()
        self.assertIn("used=2", repr(self.promotion))

    def test_repr(self):
        rep_str = repr(self.promotion)
        
        self.assertIn("id=1", rep_str)
        self.assertIn("code=SUMMER10", rep_str)
        self.assertIn("discount=10%", rep_str)
        self.assertIn("category=Electronics", rep_str)
        self.assertIn("used=0", rep_str)


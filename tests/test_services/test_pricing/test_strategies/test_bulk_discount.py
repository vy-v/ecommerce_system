import unittest
from unittest.mock import MagicMock, patch

from domain.value_objects.discount import Discount
from domain.value_objects.money import Money
from domain.models.order_item import OrderItem 
from services.pricing.strategies.bulk_discount import BulkDiscount


@patch('services.pricing.strategies.bulk_discount.Discount')
class TestBulkDiscount(unittest.TestCase):

    def setUp(self):
        self.strategy = BulkDiscount()
        self.mock_base_total = MagicMock(spec=Money)
        self.mock_discounted_total = MagicMock(spec=Money)

    def _create_mock_items(self, quantities):
        items = []
        for q in quantities:
            item = MagicMock(spec=OrderItem)
            item.quantity = q
            items.append(item)
        return items

    def test_no_discount_below_threshold(self, mock_Discount):
        mock_items = self._create_mock_items([1, 3])
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            order_items=mock_items
        )
        
        mock_Discount.assert_not_called()
        self.assertEqual(result, self.mock_base_total)

    def test_tier_1_discount_5_items(self, mock_Discount):        
        mock_Discount.return_value.apply.return_value = self.mock_discounted_total
        mock_items = self._create_mock_items([2, 3])
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            order_items=mock_items
        )
        
        mock_Discount.assert_called_once_with(2.0)
        mock_Discount.return_value.apply.assert_called_once_with(self.mock_base_total)
        
        self.assertEqual(result, self.mock_discounted_total)

    def test_tier_1_discount_between_5_and_10(self, mock_Discount):        
        mock_Discount.return_value.apply.return_value = self.mock_discounted_total
        
        mock_items = self._create_mock_items([5, 4])
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            order_items=mock_items
        )
        
        mock_Discount.assert_called_once_with(2.0)
        self.assertEqual(result, self.mock_discounted_total)

    def test_tier_2_discount_10_items(self, mock_Discount):        
        mock_Discount.return_value.apply.return_value = self.mock_discounted_total
        
        mock_items = self._create_mock_items([5, 5])
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            order_items=mock_items
        )
        
        mock_Discount.assert_called_once_with(5.0)
        self.assertEqual(result, self.mock_discounted_total)

    def test_tier_2_discount_above_10_items(self, mock_Discount):        
        mock_Discount.return_value.apply.return_value = self.mock_discounted_total
        
        mock_items = self._create_mock_items([10, 10])
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            order_items=mock_items
        )
        
        mock_Discount.assert_called_once_with(5.0)
        self.assertEqual(result, self.mock_discounted_total)

    def test_no_discount_no_items(self, mock_Discount):
        
        result = self.strategy.apply_discount(
            self.mock_base_total,
            order_items=[]
        )
        
        mock_Discount.assert_not_called()
        self.assertEqual(result, self.mock_base_total)

    def test_no_discount_context_missing(self, mock_Discount):
        result = self.strategy.apply_discount(self.mock_base_total)
        
        mock_Discount.assert_not_called()
        self.assertEqual(result, self.mock_base_total)


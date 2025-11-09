import unittest
from unittest.mock import MagicMock
from decimal import Decimal

from domain.value_objects.money import Money
from domain.value_objects.discount import Discount
from domain.models.order_item import OrderItem


class TestOrderItem(unittest.TestCase):

    def setUp(self):
        self.unit_price = Money(Decimal("100.00"), "USD")
        self.mock_discount = MagicMock(spec=Discount)
        self.mock_discount.percentage = Decimal("10") 
        self.mock_discount.__repr__ = lambda s: "Discount(10%)" 

        self.order_item = OrderItem(
            product_id=101,
            quantity=2,
            unit_price=self.unit_price
        )

    def test_valid_order_item(self):
        self.assertEqual(self.order_item.product_id, 101)
        self.assertEqual(self.order_item.quantity, 2)
        self.assertEqual(self.order_item.unit_price, self.unit_price)
        self.assertIsNone(self.order_item.discount)

    def test_item_id_equals_product_id(self):
        self.assertEqual(self.order_item.item_id, 101)
        self.assertEqual(self.order_item.item_id, self.order_item.product_id)

    def test_order_item_with_discount(self):
        item_with_discount = OrderItem(
            product_id=102,
            quantity=1,
            unit_price=self.unit_price,
            discount=self.mock_discount
        )
        self.assertEqual(item_with_discount.product_id, 102)
        self.assertEqual(item_with_discount.discount, self.mock_discount)

    def test_order_item_with_zero_quantity(self):
        with self.assertRaises(ValueError) as context:
            OrderItem(product_id=1, quantity=0, unit_price=self.unit_price)
        self.assertEqual(str(context.exception), "Quantity must be greater than zero.")

    def test_order_item_with_negative_quantity(self):
        with self.assertRaises(ValueError) as context:
            OrderItem(product_id=1, quantity=-1, unit_price=self.unit_price)
        self.assertEqual(str(context.exception), "Quantity must be greater than zero.")

    def test_unit_price_decimal(self):
        price_decimal = Decimal("50.75")
        item = OrderItem(product_id=1, quantity=1, unit_price=price_decimal)
        self.assertIsInstance(item.unit_price, Money)
        self.assertEqual(item.unit_price.amount, price_decimal)
        
    def test_unit_price_float(self):
        price_float = 25.99
        item = OrderItem(product_id=1, quantity=1, unit_price=price_float)
        self.assertIsInstance(item.unit_price, Money)
        self.assertEqual(item.unit_price.amount, Decimal("25.99"))

    def test_subtotal_calculation(self):
        expected_subtotal = Money(Decimal("200.00"), "USD")
        self.assertEqual(self.order_item.subtotal(), expected_subtotal)

    def test_apply_discount(self):
        self.assertIsNone(self.order_item.discount)
        self.order_item.apply_discount(self.mock_discount)
        self.assertEqual(self.order_item.discount, self.mock_discount)

    def test_total_price_no_discount(self):
        expected_total = Money(Decimal("200.00"), "USD")
        self.assertEqual(self.order_item.total_price, expected_total)
        self.assertEqual(self.order_item.total_price, self.order_item.subtotal())

    def test_total_price_with_discount(self):
        self.order_item.apply_discount(self.mock_discount)
        expected_total = Money(Decimal("180.00"), "USD")
        self.assertEqual(self.order_item.total_price, expected_total)

    def test_total_price_different_values(self):
        item = OrderItem(
            product_id=103,
            quantity=3,
            unit_price=Money(Decimal("10.50"), "EUR"),
            discount=MagicMock(spec=Discount, percentage=Decimal("20"))
        )
        expected_total = Money(Decimal("25.20"), "EUR")
        self.assertEqual(item.total_price, expected_total)

    def test_repr_no_discount(self):
        rep_str = repr(self.order_item)
        self.assertIn("OrderItem(product_id=101", rep_str)
        self.assertIn("quantity=2", rep_str)
        self.assertIn("unit_price=100.00 USD", rep_str)
        self.assertIn("discount=None", rep_str)
        self.assertIn("total=200.00 USD", rep_str) 
        
    def test_repr_with_discount(self):
        self.order_item.apply_discount(self.mock_discount)
        rep_str = repr(self.order_item)
        
        self.assertIn("OrderItem(product_id=101", rep_str)
        self.assertIn("quantity=2", rep_str)
        self.assertIn("unit_price=100.00 USD", rep_str)
        self.assertIn("discount=10%", rep_str) 
        self.assertIn("total=180.00 USD", rep_str) 


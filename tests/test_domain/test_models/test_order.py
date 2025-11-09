import unittest
from unittest.mock import MagicMock
from datetime import datetime
from decimal import Decimal
from domain.enums.order_status import OrderStatus
from domain.enums.payment_type import PaymentType
from domain.value_objects.money import Money
from domain.value_objects.tracking_number import TrackingNumber
from domain.models.order import Order
from domain.models.order_item import OrderItem


class TestOrder(unittest.TestCase):

    def setUp(self):
        self.mock_item_1 = MagicMock(spec=OrderItem)
        self.mock_item_1.subtotal.return_value = Money(Decimal("100.00"), "USD")
        self.mock_item_2 = MagicMock(spec=OrderItem)
        self.mock_item_2.subtotal.return_value = Money(Decimal("50.50"), "USD")
        self.items_list = [self.mock_item_1, self.mock_item_2]
        self.created_at = datetime.now()
        self.total_price = Money(Decimal("160.50"), "USD") 
        self.shipping_cost = Money(Decimal("10.00"), "USD")

        self.order = Order(
            order_id=1,
            customer_id=101,
            items=self.items_list,
            status=OrderStatus.PENDING,
            created_at=self.created_at,
            total_price=self.total_price,
            shipping_cost=self.shipping_cost
        )

    def test_valid_order(self):
        self.assertEqual(self.order.order_id, 1)
        self.assertEqual(self.order.customer_id, 101)
        self.assertEqual(self.order.items, self.items_list)
        self.assertEqual(self.order.status, OrderStatus.PENDING)
        self.assertEqual(self.order.created_at, self.created_at)
        self.assertEqual(self.order.total_price, self.total_price)
        self.assertEqual(self.order.shipping_cost, self.shipping_cost)
        
        self.assertIsNone(self.order.tracking_number)
        self.assertIsNone(self.order.payment_method)

    def test_order_no_items(self):
        with self.assertRaises(ValueError) as context:
            Order(
                order_id=2,
                customer_id=102,
                items=[], 
                status=OrderStatus.PENDING,
                created_at=self.created_at,
                total_price=Money(Decimal("0"), "USD"),
                shipping_cost=Money(Decimal("0"), "USD")
            )
        self.assertEqual(str(context.exception), "Order must contain at least one item.")

    def test_status_setter(self):
        self.order.status = OrderStatus.PAID
        self.assertEqual(self.order.status, OrderStatus.PAID)

    def test_subtotal_calculates(self):
        expected_subtotal = Money(Decimal("150.50"), "USD")
        calculated_subtotal = self.order.subtotal()
        self.mock_item_1.subtotal.assert_called_once()
        self.mock_item_2.subtotal.assert_called_once()
        self.assertEqual(calculated_subtotal, expected_subtotal)

    def test_set_payment(self):
        self.assertIsNone(self.order.payment_method)
        self.order.set_payment_details(PaymentType.CREDIT_CARD)
        self.assertEqual(self.order.payment_method, PaymentType.CREDIT_CARD)

    def test_ship_order_pending(self):
        self.order.status = OrderStatus.PENDING
        tracking_val = "12345XYZ"
        self.order.ship(tracking_val)
        
        self.assertEqual(self.order.status, OrderStatus.SHIPPED)
        self.assertIsInstance(self.order.tracking_number, TrackingNumber)
        self.assertEqual(self.order.tracking_number.value, tracking_val)

    def test_ship_order_from_paid(self):
        self.order.status = OrderStatus.PAID
        tracking_val = "54321ABC"
        self.order.ship(tracking_val)
        
        self.assertEqual(self.order.status, OrderStatus.SHIPPED)
        self.assertIsInstance(self.order.tracking_number, TrackingNumber)
        self.assertEqual(self.order.tracking_number.value, tracking_val)

    def test_ship_order_cancelled(self):
        self.order.status = OrderStatus.CANCELLED
        with self.assertRaises(ValueError) as context:
            self.order.ship("123")
        self.assertIn("Cannot ship an order with status", str(context.exception))

    def test_ship_order_delivered(self):
        self.order.status = OrderStatus.DELIVERED
        with self.assertRaises(ValueError) as context:
            self.order.ship("123")
        self.assertIn("Cannot ship an order with status", str(context.exception))

    def test_cancel_order_successful(self):
        self.order.status = OrderStatus.PENDING
        self.order.cancel()
        self.assertEqual(self.order.status, OrderStatus.CANCELLED)

    def test_cancel_order_shipped(self):
        self.order.status = OrderStatus.SHIPPED
        with self.assertRaises(ValueError) as context:
            self.order.cancel()
        self.assertIn("Cannot cancel an order that is already Shipped", str(context.exception))
    
    def test_cancel_order_delivered(self):
        self.order.status = OrderStatus.DELIVERED
        with self.assertRaises(ValueError) as context:
            self.order.cancel()
        self.assertIn("Cannot cancel an order that is already Delivered", str(context.exception))
    
    def test_apply_discount(self):
        original_price = self.order.total_price
        new_discounted_price = Money(Decimal("140.00"), "USD")
        
        self.order.apply_discount_amount(new_discounted_price)
        
        self.assertNotEqual(self.order.total_price, original_price)
        self.assertEqual(self.order.total_price, new_discounted_price)

    def test_repr(self):
        rep_str = repr(self.order)
        self.assertIn("Order(id=1", rep_str)
        self.assertIn("customer_id=101", rep_str)
        self.assertIn("status=PENDING", rep_str)
        self.assertIn("total=160.50 USD", rep_str)
        self.assertIn("items=2", rep_str)
        self.assertIn(self.created_at.isoformat(), rep_str)



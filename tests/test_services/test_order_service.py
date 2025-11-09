import unittest
from unittest.mock import MagicMock, patch, call
from datetime import datetime
from decimal import Decimal

from domain.models.order import Order
from domain.models.order_item import OrderItem
from domain.models.product import Product
from domain.models.customer import Customer
from domain.value_objects.money import Money
from domain.value_objects.discount import Discount
from domain.enums.shipping_method import ShippingMethod
from domain.enums.payment_type import PaymentType
from domain.enums.order_status import OrderStatus

from services.pricing.pricing_service import PricingService
from services.notification_service import NotificationService
from services.shipping_service import ShippingService
from services.inventory_service import InventoryService
from repositories.interfaces.order_repository import OrderRepository
from repositories.interfaces.customer_repository import CustomerRepository
from services.order_service import OrderService


class TestOrderService(unittest.TestCase):

    def setUp(self):
        self.mock_order_repo = MagicMock(spec=OrderRepository)
        self.mock_customer_repo = MagicMock(spec=CustomerRepository)
        self.mock_pricing_service = MagicMock(spec=PricingService)
        self.mock_notification_service = MagicMock(spec=NotificationService)
        self.mock_inventory_service = MagicMock(spec=InventoryService)
        self.mock_shipping_service = MagicMock(spec=ShippingService)
        
        self.mock_product = MagicMock(spec=Product, product_id=1, name="Test Product")
        self.mock_products_dict = {1: self.mock_product}
        self.mock_customer = MagicMock(spec=Customer, customer_id=1)
        self.mock_order = MagicMock(spec=Order, order_id=101, customer_id=1, status=OrderStatus.PENDING)

        self.service = OrderService(
            order_repo=self.mock_order_repo,
            customer_repo=self.mock_customer_repo,
            products=self.mock_products_dict,
            pricing_service=self.mock_pricing_service,
            notification_service=self.mock_notification_service,
            inventory_service=self.mock_inventory_service,
            shipping_service=self.mock_shipping_service,
        )

    def test_get_order(self):
        self.mock_order_repo.get_by_id.return_value = self.mock_order
        
        result = self.service.get_order(101)
        
        self.mock_order_repo.get_by_id.assert_called_once_with(101)
        self.assertEqual(result, self.mock_order)

    def test_get_orders_by_customer(self):
        self.mock_order_repo.list_by_customer.return_value = [self.mock_order]
        
        result = self.service.get_orders_by_customer(1)
        
        self.mock_order_repo.list_by_customer.assert_called_once_with(1)
        self.assertEqual(result, [self.mock_order])

    def test_get_all_orders(self):
        self.mock_order_repo.list_all.return_value = [self.mock_order]
        
        result = self.service.get_all_orders()
        
        self.mock_order_repo.list_all.assert_called_once()
        self.assertEqual(result, [self.mock_order])

    @patch('services.order_service.datetime')
    @patch('services.order_service.Order')
    def test_create_order(self, mock_Order, mock_datetime):
        mock_now = datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.now.return_value = mock_now
        
        mock_item = MagicMock(spec=OrderItem, product_id=1, quantity=2)
        mock_order_items = [mock_item]
        
        mock_inventory_item = MagicMock(spec=Product, quantity_available=10)
        self.mock_inventory_service.get_product.return_value = mock_inventory_item
        
        self.mock_customer_repo.get_by_id.return_value = self.mock_customer
        
        mock_subtotal = MagicMock(spec=Money, amount=Decimal("100.00"))
        mock_shipping = MagicMock(spec=Money, amount=Decimal("10.00"))
        mock_total = MagicMock(spec=Money, amount=Decimal("110.00"))
        mock_pricing_components = {
            "total_price": mock_total,
            "shipping_cost": mock_shipping,
            "subtotal": mock_subtotal
        }
        self.mock_pricing_service.calculate_final_price.return_value = mock_pricing_components
        
        self.mock_order_repo.next_id.return_value = 101
        mock_new_order = MagicMock(spec=Order, order_id=101)
        mock_Order.return_value = mock_new_order

        order = self.service.create_order(
            customer_id=1,
            order_items=mock_order_items,
            payment_type=PaymentType.CREDIT_CARD,
            shipping_method=ShippingMethod.STANDARD,
            promotion_code="PROMO10"
        )
        
        self.mock_customer_repo.get_by_id.assert_called_once_with(1)
        self.mock_inventory_service.get_product.assert_called_once_with(1)
        
        self.mock_pricing_service.calculate_final_price.assert_called_once_with(
            order_items=mock_order_items,
            customer=self.mock_customer,
            products=self.mock_products_dict,
            shipping_method=ShippingMethod.STANDARD,
            promotion_code="PROMO10"
        )
        
        self.mock_inventory_service.update_stock.assert_called_once_with(1, -2, "order_placed")
        
        mock_Order.assert_called_once_with(
            order_id=101,
            customer_id=1,
            items=mock_order_items,
            status=OrderStatus.PENDING,
            created_at=mock_now,
            total_price=mock_total,
            shipping_cost=mock_shipping
        )
        
        mock_new_order.set_payment_details.assert_called_once_with(PaymentType.CREDIT_CARD)
        self.mock_order_repo.save.assert_called_once_with(mock_new_order)
        self.mock_customer_repo.add_loyalty_points.assert_called_once_with(1, 100) 
        self.mock_notification_service.send_order_confirmation.assert_called_once_with(
            self.mock_customer, 101, 110.00 
        )
        
        self.assertEqual(order, mock_new_order)

    def test_customer_not_found(self):
        self.mock_customer_repo.get_by_id.return_value = None
        
        order = self.service.create_order(1, [], PaymentType.CREDIT_CARD, ShippingMethod.STANDARD)
        
        self.assertIsNone(order)
        self.mock_order_repo.save.assert_not_called()

    def test_not_enough_stock(self):
        self.mock_customer_repo.get_by_id.return_value = self.mock_customer
        
        mock_item = MagicMock(spec=OrderItem, product_id=1, quantity=10)
        mock_inventory_item = MagicMock(spec=Product, quantity_available=5)
        self.mock_inventory_service.get_product.return_value = mock_inventory_item
        
        order = self.service.create_order(1, [mock_item], PaymentType.CREDIT_CARD, ShippingMethod.STANDARD)
        
        self.assertIsNone(order)
        self.mock_order_repo.save.assert_not_called()
        self.mock_pricing_service.calculate_final_price.assert_not_called()
    
    def test_ship_order(self):
        self.mock_order_repo.get_by_id.return_value = self.mock_order
        self.mock_customer_repo.get_by_id.return_value = self.mock_customer
        
        mock_shipment = {"shipment_id": "S123", "tracking": "T123"}
        self.mock_shipping_service.create_shipment.return_value = mock_shipment
        
        result = self.service.ship_order(101)
        
        self.mock_shipping_service.create_shipment.assert_called_once_with(self.mock_order, self.mock_customer)
        self.assertEqual(self.mock_order.status, OrderStatus.SHIPPED)
        self.mock_order_repo.save.assert_called_once_with(self.mock_order)
        self.assertEqual(result, mock_shipment)


    def test_cancel_order(self):
        mock_item = MagicMock(spec=OrderItem, product_id=1, quantity=2)
        self.mock_order.items = [mock_item]
        self.mock_order.status = OrderStatus.PENDING 
        
        self.mock_order_repo.get_by_id.return_value = self.mock_order
        self.mock_customer_repo.get_by_id.return_value = self.mock_customer
        
        result = self.service.cancel_order(101, "Customer request")
        
        self.assertTrue(result)
        self.mock_inventory_service.update_stock.assert_called_once_with(1, 2, "order_canceled")
        self.mock_order.cancel.assert_called_once()
        self.mock_order_repo.save.assert_called_once_with(self.mock_order)
        self.mock_notification_service.send_order_cancellation_notice.assert_called_once_with(
            self.mock_customer, 101, "Customer request"
        )

    def test_cancel_order_shipped(self):
        self.mock_order.status = OrderStatus.SHIPPED
        self.mock_order_repo.get_by_id.return_value = self.mock_order
        
        result = self.service.cancel_order(101, "Test")
        
        self.assertFalse(result)
        self.mock_inventory_service.update_stock.assert_not_called()
        self.mock_order_repo.save.assert_not_called()
        self.mock_notification_service.send_order_cancellation_notice.assert_not_called()
    
    def test_apply_discount_to_order(self):
        mock_original_price = MagicMock(spec=Money)
        mock_new_price = MagicMock(spec=Money, amount=Decimal("90.00"))
        
        self.mock_order.total_price = mock_original_price
        self.mock_order_repo.get_by_id.return_value = self.mock_order
        
        mock_discount = MagicMock(spec=Discount)
        mock_discount.apply.return_value = mock_new_price
        
        result = self.service.apply_discount_to_order(101, mock_discount)
        
        mock_discount.apply.assert_called_once_with(mock_original_price)
        self.mock_order.apply_discount_amount.assert_called_once_with(mock_new_price)
        self.mock_order_repo.save.assert_called_once_with(self.mock_order)
        self.assertEqual(result, self.mock_order)

    
    def test_update_order_delivered(self):
        self.mock_order_repo.get_by_id.return_value = self.mock_order
        
        result = self.service.update_order_status(101, "DELIVERED")
        
        self.assertEqual(self.mock_order.status, OrderStatus.DELIVERED)
        self.mock_order_repo.save.assert_called_once_with(self.mock_order)
        self.assertEqual(result, self.mock_order)
        self.mock_shipping_service.create_shipment.assert_not_called()

    def test_update_order_shipped(self):
        self.mock_order_repo.get_by_id.return_value = self.mock_order
        self.mock_customer_repo.get_by_id.return_value = self.mock_customer
        
        result = self.service.update_order_status(101, "SHIPPED")
        
        self.mock_shipping_service.create_shipment.assert_called_once_with(self.mock_order, self.mock_customer)
        self.assertEqual(self.mock_order.status, OrderStatus.SHIPPED)
        self.mock_order_repo.save.assert_called_once_with(self.mock_order)
        self.assertEqual(result, self.mock_order)
        
    def test_update_order_invalid(self):
        self.mock_order_repo.get_by_id.return_value = self.mock_order
        
        result = self.service.update_order_status(101, "INVALID_STATUS")
        
        self.assertIsNone(result)
        self.mock_order_repo.save.assert_not_called()

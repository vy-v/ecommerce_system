import unittest
from unittest.mock import MagicMock, patch, call
import datetime

from domain.models.customer import Customer
from domain.models.order import Order
from domain.models.product import Product
from domain.models.supplier import Supplier
from domain.value_objects.email import Email
from domain.value_objects.phone_number import PhoneNumber
from domain.enums.membership_tier import MembershipTier
from domain.enums.customer_segment import CustomerSegment

from services.notification_service import NotificationService


class TestNotificationService(unittest.TestCase):

    def setUp(self):
        self.service = NotificationService()
        
        self.mock_phone = MagicMock(spec=PhoneNumber)
        self.mock_phone.number = "123-4567"
        
        self.mock_customer = MagicMock(spec=Customer, phone=self.mock_phone)
        self.mock_customer.email = "test@example.com"

    @patch('services.notification_service.print')
    def test_send_confirmation(self, mock_print):        
        self.service.send_order_confirmation(self.mock_customer, 101, 99.50)
        expected_calls = [
            call("To: test@example.com: Order 101 confirmed! Total: $99.50"),
            call("SMS to 123-4567: Order 101 confirmed")
        ]
        mock_print.assert_has_calls(expected_calls)
        self.assertEqual(mock_print.call_count, 2)

    @patch('services.notification_service.print')
    def test_send_confirmation_no_phone(self, mock_print):
        mock_customer_no_phone = MagicMock(spec=Customer, phone=None)
        mock_customer_no_phone.email = "test@example.com"
        
        self.service.send_order_confirmation(mock_customer_no_phone, 102, 75.00)
        
        mock_print.assert_called_once_with("To: test@example.com: Order 102 confirmed! Total: $75.00")

    @patch('services.notification_service.print')
    def test_notify_supplier_reorder(self, mock_print):        
        mock_product = MagicMock(spec=Product)
        mock_product.name = "Laptop" 

        mock_supplier = MagicMock(spec=Supplier)
        mock_supplier.email = "supplier@acme.com"
        
        self.service.notify_supplier_reorder(mock_product, mock_supplier)
        
        mock_print.assert_called_once_with("Email to supplier@acme.com: Low stock alert for Laptop")

    @patch('services.notification_service.print')
    def test_send__cancellation(self, mock_print):
        self.service.send_order_cancellation_notice(self.mock_customer, 103, "Out of stock")
        
        mock_print.assert_called_once_with("To: test@example.com: Order 103 has been cancelled. Reason: Out of stock")

    @patch('services.notification_service.print')
    def test_send_status_update(self, mock_print):
        self.service.send_order_status_update(self.mock_customer, 104, "SHIPPED")
        
        mock_print.assert_called_once_with("To: test@example.com: Order 104 status changed to SHIPPED")

    @patch('services.notification_service.print')
    def test_send_marketing_email_all_customers(self, mock_print):        
        cust1 = MagicMock(spec=Customer)
        cust1.email = "a@a.com"
        cust2 = MagicMock(spec=Customer)
        cust2.email = "b@b.com"
        customers = [cust1, cust2]
        
        self.service.send_marketing_email(customers, CustomerSegment.ALL, "Big sale!")
        
        expected_calls = [
            call("Email to a@a.com: Big sale!"),
            call("Email to b@b.com: Big sale!")
        ]
        mock_print.assert_has_calls(expected_calls)
        self.assertEqual(mock_print.call_count, 2)

    @patch('services.notification_service.print')
    def test_send_marketing_email_gold_customers(self, mock_print):        
        cust_gold = MagicMock(spec=Customer, membership_tier=MembershipTier.GOLD)
        cust_gold.email = "gold@g.com"
        cust_silver = MagicMock(spec=Customer, membership_tier=MembershipTier.SILVER)
        cust_silver.email = "silver@s.com"
        customers = [cust_gold, cust_silver]
        
        self.service.send_marketing_email(customers, CustomerSegment.GOLD, "Gold only!")
        
        mock_print.assert_called_once_with("Email to gold@g.com: Gold only!")

    @patch('services.notification_service.datetime')
    @patch('services.notification_service.print')
    def test_send_marketing_email_inactive_customers(self, mock_print, mock_datetime_module):
        mock_now = datetime.datetime(2025, 12, 1)
        mock_datetime_module.datetime.now.return_value = mock_now 
        mock_datetime_module.timedelta = datetime.timedelta 
        
        order_recent = MagicMock(spec=Order, created_at=mock_now - datetime.timedelta(days=30)) 
        order_old = MagicMock(spec=Order, created_at=mock_now - datetime.timedelta(days=100))  
        orders_dict = {1: order_recent, 2: order_old}

        cust_active = MagicMock(
            spec=Customer,
            email=MagicMock(value="active@a.com"),
            order_history=[1]
        )
        cust_inactive = MagicMock(
            spec=Customer,
            email="inactive@i.com",
            order_history=[2]
        )
        cust_new = MagicMock(
            spec=Customer,
            email="new@n.com",
            order_history=[]
        )
        customers = [cust_active, cust_inactive, cust_new]

        self.service.send_marketing_email(
            customers, CustomerSegment.INACTIVE, "We miss you!", orders_dict
        )
        expected_calls = [
            call("Email to inactive@i.com: We miss you!"),
            call("Email to new@n.com: We miss you!")
        ]
        mock_print.assert_has_calls(expected_calls)
        self.assertEqual(mock_print.call_count, 2)


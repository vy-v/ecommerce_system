import unittest
from unittest.mock import MagicMock, patch, call
from datetime import datetime
from decimal import Decimal

from domain.models.order import Order
from domain.models.order_item import OrderItem
from domain.models.product import Product
from domain.models.customer import Customer
from domain.value_objects.category import Category 
from domain.value_objects.money import Money
from domain.enums.order_status import OrderStatus

from services.customer_service import CustomerService
from services.order_service import OrderService
from services.reporting_service import ReportingService


class TestReportingService(unittest.TestCase):

    def setUp(self):
        self.mock_customer_service = MagicMock(spec=CustomerService)
        self.mock_customer_service._customer_repo = MagicMock()
        self.mock_customer_service._customer_repo = MagicMock()
        self.mock_order_service = MagicMock(spec=OrderService)
        
        self.mock_category_electronics = MagicMock(spec=Category, name="Electronics")
        self.mock_category_books = MagicMock(spec=Category, name="Books")

        self.mock_product_1 = MagicMock(
            spec=Product, product_id=1, category=self.mock_category_electronics
        )
        self.mock_product_2 = MagicMock(
            spec=Product, product_id=2, category=self.mock_category_books
        )
        self.mock_products_dict = {
            1: self.mock_product_1,
            2: self.mock_product_2
        }
        
        self.service = ReportingService(
            customer_service=self.mock_customer_service,
            order_service=self.mock_order_service,
            products=self.mock_products_dict,
        )

    def test_get_customer_lifetime_value(self):
        mock_price_100 = MagicMock(spec=Money, amount=Decimal("100.00"))
        mock_price_50 = MagicMock(spec=Money, amount=Decimal("50.50"))
        mock_price_200_cancelled = MagicMock(spec=Money, amount=Decimal("200.00"))
        mock_price_75_other_cust = MagicMock(spec=Money, amount=Decimal("75.00"))
        
        mock_order_1_cust_1 = MagicMock(
            spec=Order, customer_id=1, status=OrderStatus.DELIVERED, total_price=mock_price_100
        )
        mock_order_2_cust_1 = MagicMock(
            spec=Order, customer_id=1, status=OrderStatus.PAID, total_price=mock_price_50
        )
        mock_order_3_cust_1_cancelled = MagicMock(
            spec=Order, customer_id=1, status=OrderStatus.CANCELLED, total_price=mock_price_200_cancelled
        )
        mock_order_4_cust_2 = MagicMock(
            spec=Order, customer_id=2, status=OrderStatus.PAID, total_price=mock_price_75_other_cust
        )
        
        all_orders = [
            mock_order_1_cust_1, 
            mock_order_2_cust_1, 
            mock_order_3_cust_1_cancelled, 
            mock_order_4_cust_2
        ]
        self.mock_order_service.get_all_orders.return_value = all_orders

        ltv = self.service.get_customer_lifetime_value(customer_id=1)
        
        self.mock_order_service.get_all_orders.assert_called_once()
        self.assertEqual(ltv, 150.50)

    def test_get_customer_lifetime_value_no_orders(self):        
        self.mock_order_service.get_all_orders.return_value = []
        ltv = self.service.get_customer_lifetime_value(customer_id=1)
        self.assertEqual(ltv, 0.0)

    @patch.object(ReportingService, 'get_customer_lifetime_value')
    def test_generate_sales_report(self, mock_get_ltv):
        start_date = datetime(2025, 1, 1)
        end_date = datetime(2025, 1, 31)

        mock_item_p1 = MagicMock(spec=OrderItem, product_id=1, quantity=2)
        mock_item_p1.subtotal.return_value = MagicMock(amount=Decimal("200.00"))
        
        mock_item_p2 = MagicMock(spec=OrderItem, product_id=2, quantity=5)
        mock_item_p2.subtotal.return_value = MagicMock(amount=Decimal("50.00"))
        
        mock_item_p1_other = MagicMock(spec=OrderItem, product_id=1, quantity=1)
        mock_item_p1_other.subtotal.return_value = MagicMock(amount=Decimal("100.00"))

        mock_order_1 = MagicMock(
            spec=Order, 
            created_at=datetime(2025, 1, 10), 
            status=OrderStatus.DELIVERED,
            total_price=MagicMock(amount=Decimal("250.00")),
            items=[mock_item_p1, mock_item_p2]
        )
        mock_order_2 = MagicMock(
            spec=Order,
            created_at=datetime(2025, 1, 20),
            status=OrderStatus.PAID,
            total_price=MagicMock(amount=Decimal("100.00")),
            items=[mock_item_p1_other]
        )
        mock_order_3_cancelled = MagicMock(
            spec=Order,
            created_at=datetime(2025, 1, 15),
            status=OrderStatus.CANCELLED,
            total_price=MagicMock(amount=Decimal("999.00")),
            items=[]
        )
        mock_order_4_before = MagicMock(
            spec=Order, created_at=datetime(2024, 12, 31), status=OrderStatus.PAID
        )
        mock_order_5_after = MagicMock(
            spec=Order, created_at=datetime(2025, 2, 1), status=OrderStatus.PAID
        )

        all_orders = [
            mock_order_1, 
            mock_order_2, 
            mock_order_3_cancelled, 
            mock_order_4_before, 
            mock_order_5_after
        ]
        self.mock_order_service.get_all_orders.return_value = all_orders
        
        mock_cust_1 = MagicMock(spec=Customer, customer_id=101)
        mock_cust_2 = MagicMock(spec=Customer, customer_id=102)
        self.mock_customer_service._customer_repo.list_all.return_value = [mock_cust_1, mock_cust_2]
        
        def ltv_side_effect(customer_id):
            if customer_id == 101: return 500.0
            if customer_id == 102: return 1500.0
        mock_get_ltv.side_effect = ltv_side_effect

        report = self.service.generate_sales_report(start_date, end_date)
        
        self.assertEqual(report["total_sales"], 350.0) 
        self.assertEqual(report["total_orders"], 2)
        self.assertEqual(report["cancelled_orders"], 1)
        
        expected_products_sold = {1: 3, 2: 5}
        self.assertEqual(report["products_sold"], expected_products_sold)

        expected_revenue = {
            self.mock_category_electronics: 300.0,
            self.mock_category_books: 50.0
        }
        self.assertEqual(report["revenue_by_category"], expected_revenue)
        self.assertEqual(
            list(report["revenue_by_category"].keys()), 
            [self.mock_category_electronics, self.mock_category_books]
        )
        
        self.mock_customer_service._customer_repo.list_all.assert_called_once()
        mock_get_ltv.assert_has_calls([call(101), call(102)], any_order=True)
        
        expected_top_customers = [(102, 1500.0), (101, 500.0)]
        self.assertEqual(report["top_customers"], expected_top_customers)



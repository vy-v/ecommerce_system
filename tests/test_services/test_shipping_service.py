import unittest
from unittest.mock import MagicMock, patch, call
from decimal import Decimal
import datetime

from domain.value_objects.money import Money
from domain.value_objects.weight import Weight
from domain.enums.shipping_method import ShippingMethod
from domain.enums.membership_tier import MembershipTier
from domain.models.order import Order
from domain.models.customer import Customer

from services.notification_service import NotificationService
from services.shipping_service import ShippingService


class TestShippingService(unittest.TestCase):

    def setUp(self):
        self.mock_notification_service = MagicMock(spec=NotificationService)
        
        self.service = ShippingService(self.mock_notification_service)
        
        self.mock_customer_gold = MagicMock(
            spec=Customer, membership_tier=MembershipTier.GOLD
        )
        self.mock_customer_standard = MagicMock(
            spec=Customer, membership_tier=MembershipTier.STANDARD
        )
        self.mock_weight_10kg = MagicMock(spec=Weight, kilograms=10.0)
        self.mock_subtotal_usd = MagicMock(spec=Money, currency="USD")

    @patch('services.shipping_service.Money')
    def test_calculate_cost_standard(self, mock_Money):
        expected_cost = Decimal("13.00")
        
        self.service.calculate_cost(
            self.mock_subtotal_usd,
            self.mock_weight_10kg,
            ShippingMethod.STANDARD,
            self.mock_customer_standard
        )
        
        mock_Money.assert_called_once_with(expected_cost, "USD")

    @patch('services.shipping_service.Money')
    def test_calculate_cost_express_standard(self, mock_Money):
        expected_cost = Decimal("30.00")
        
        self.service.calculate_cost(
            self.mock_subtotal_usd,
            self.mock_weight_10kg,
            ShippingMethod.EXPRESS,
            self.mock_customer_standard
        )
        
        mock_Money.assert_called_once_with(expected_cost, "USD")

    @patch('services.shipping_service.Money')
    def test_calculate_cost_overnight(self, mock_Money):
        expected_cost = Decimal("60.00")
        
        self.service.calculate_cost(
            self.mock_subtotal_usd,
            self.mock_weight_10kg,
            ShippingMethod.OVERNIGHT,
            self.mock_customer_standard
        )
        
        mock_Money.assert_called_once_with(expected_cost, "USD")

    @patch('services.shipping_service.Money')
    def test_calculate_cost_gold_discount(self, mock_Money):
        expected_cost = Decimal("15.00")
        
        self.service.calculate_cost(
            self.mock_subtotal_usd,
            self.mock_weight_10kg,
            ShippingMethod.EXPRESS,
            self.mock_customer_gold  
        )
        mock_Money.assert_called_with(expected_cost, "USD")
        self.assertEqual(mock_Money.call_count, 2)

    @patch('services.shipping_service.Money')
    def test_calculate_cost_gold_no_discount(self, mock_Money):
        expected_cost = Decimal("13.00")
        
        self.service.calculate_cost(
            self.mock_subtotal_usd,
            self.mock_weight_10kg,
            ShippingMethod.STANDARD, 
            self.mock_customer_gold
        )
        mock_Money.assert_called_once_with(expected_cost, "USD")

    @patch('services.shipping_service.Money')
    def test_calculate_cost_unknown_method(self, mock_Money):        
        expected_cost = Decimal("0.00")
        
        self.service.calculate_cost(
            self.mock_subtotal_usd,
            self.mock_weight_10kg,
            None, 
            self.mock_customer_standard
        )
        
        mock_Money.assert_called_once_with(expected_cost, "USD")

    @patch('services.shipping_service.datetime')
    @patch('services.shipping_service.random.randint')
    def test_create_shipment_new_tracking(self, mock_randint, mock_datetime):
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.now.return_value = mock_now
        
        mock_randint.return_value = 4567 
        
        mock_order = MagicMock(
            spec=Order,
            order_id=101,
            tracking_number=None,
            status=MagicMock(value="SHIPPED")
        )
        
        mock_customer = MagicMock(spec=Customer)
        shipment = self.service.create_shipment(mock_order, mock_customer)
        
        expected_tracking = "TRACK1014567"
        
        mock_order.ship.assert_called_once_with(expected_tracking)
        
        self.assertEqual(shipment["shipment_id"], 1)
        self.assertEqual(shipment["order_id"], 101)
        self.assertEqual(self.service._next_shipment_id, 2)
        self.assertIn(1, self.service._shipments)
        
        self.mock_notification_service.send_order_status_update.assert_called_once_with(
            mock_customer, 101, "SHIPPED"
        )

    @patch('services.shipping_service.datetime')
    def test_create_shipment_existing_tracking(self, mock_datetime):
        mock_now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.now.return_value = mock_now
        
        mock_tracking = MagicMock(value="ALREADY_TRACKED")
        mock_order = MagicMock(
            spec=Order,
            order_id=102,
            tracking_number=mock_tracking, 
            status=MagicMock(value="SHIPPED")
        )
        
        mock_customer = MagicMock(spec=Customer)
        shipment = self.service.create_shipment(mock_order, mock_customer)
        mock_order.ship.assert_not_called()
        
        self.assertEqual(shipment["tracking_number"], "ALREADY_TRACKED")
        self.assertEqual(shipment["shipment_id"], 1)
        self.mock_notification_service.send_order_status_update.assert_called_once()

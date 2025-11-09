import unittest
from unittest.mock import MagicMock, patch, call

from domain.models.customer import Customer
from domain.enums.membership_tier import MembershipTier
from domain.value_objects.email import Email
from repositories.interfaces.customer_repository import CustomerRepository
from services.notification_service import NotificationService
from services.customer_service import CustomerService


class TestCustomerService(unittest.TestCase):

    def setUp(self):
        self.mock_customer_repo = MagicMock(spec=CustomerRepository)
        self.mock_notification_service = MagicMock(spec=NotificationService)
        self.mock_reporting_service = MagicMock() 
        
        self.customer_service = CustomerService(
            customer_repo=self.mock_customer_repo,
            notification_service=self.mock_notification_service
        )
        
        self.customer_service.set_reporting_service(self.mock_reporting_service)

    @patch('services.customer_service.LoyaltyPoints')
    @patch('services.customer_service.Address')
    @patch('services.customer_service.PhoneNumber')
    @patch('services.customer_service.Customer')
    def test_add_customer(
        self, mock_Customer, mock_PhoneNumber, mock_Address, mock_LoyaltyPoints
    ):
        self.mock_customer_repo.get_by_id.return_value = None
        mock_email = Email("test@example.com")
        mock_phone_vo = MagicMock()
        mock_addr_vo = MagicMock()
        mock_points_vo = MagicMock()
        mock_PhoneNumber.return_value = mock_phone_vo
        mock_Address.return_value = mock_addr_vo
        mock_LoyaltyPoints.return_value = mock_points_vo
        mock_new_customer = MagicMock(spec=Customer)
        mock_Customer.return_value = mock_new_customer

        customer = self.customer_service.add_customer(
            customer_id=1,
            name="John Doe",
            email=mock_email,
            membership_tier=MembershipTier.STANDARD,
            phone="123456789",
            addr="123 Main St, New York 10001"
        )
        self.mock_customer_repo.get_by_id.assert_called_with(1)
        
        mock_PhoneNumber.assert_called_once_with("123456789")
        mock_Address.assert_called_once_with("123 Main St", "New York", "10001")
        mock_LoyaltyPoints.assert_called_once_with(0)
        
        mock_Customer.assert_called_once_with(
            customer_id=1,
            name="John Doe",
            email=mock_email,
            membership_tier=MembershipTier.STANDARD,
            phone=mock_phone_vo,
            address=mock_addr_vo,
            loyalty_points=mock_points_vo
        )
        
        self.mock_customer_repo.save.assert_called_once_with(mock_new_customer)
        
        self.assertEqual(customer, mock_new_customer)

    @patch('services.customer_service.LoyaltyPoints')
    @patch('services.customer_service.Address')
    @patch('services.customer_service.PhoneNumber')
    @patch('services.customer_service.Customer')
    def test_add_customer_default(
        self, mock_Customer, mock_PhoneNumber, mock_Address, mock_LoyaltyPoints
    ):    
        self.mock_customer_repo.get_by_id.return_value = None
        mock_email = Email("test@example.com")
        
        self.customer_service.add_customer(
            customer_id=1,
            name="Jane Doe",
            email=mock_email,
            membership_tier=MembershipTier.STANDARD
        )
        
        mock_PhoneNumber.assert_called_once_with("0000000") 
        mock_Address.assert_called_once_with("Unknown Street", "Unknown City", "00000")

    def test_add_customer_fails(self):
        self.mock_customer_repo.get_by_id.return_value = MagicMock(spec=Customer)
        
        with self.assertRaises(ValueError) as context:
            self.customer_service.add_customer(
                customer_id=1,
                name="John Doe",
                email=Email("test@example.com"),
                membership_tier=MembershipTier.STANDARD
            )
        self.assertEqual(str(context.exception), "Customer with ID 1 already exists")

    def test_add_customer_invalid_address(self):
        self.mock_customer_repo.get_by_id.return_value = None
        
        with self.assertRaises(ValueError) as context:
            self.customer_service.add_customer(
                customer_id=1,
                name="John Doe",
                email=Email("test@example.com"),
                membership_tier=MembershipTier.STANDARD,
                addr="123 Main St New York 10001" 
            )
        self.assertIn("Invalid address format", str(context.exception))

    def test_get_customer(self):        
        mock_customer = MagicMock(spec=Customer)
        self.mock_customer_repo.get_by_id.return_value = mock_customer
        
        customer = self.customer_service.get_customer(1)
        
        self.mock_customer_repo.get_by_id.assert_called_once_with(1)
        self.assertEqual(customer, mock_customer)

    def test_get_customer_not_found(self):        
        self.mock_customer_repo.get_by_id.return_value = None
        
        customer = self.customer_service.get_customer(1)
        
        self.mock_customer_repo.get_by_id.assert_called_once_with(1)
        self.assertIsNone(customer)

    def test_add_loyalty_points(self):        
        mock_customer = MagicMock(spec=Customer)
        self.mock_customer_repo.get_by_id.return_value = mock_customer
        
        self.customer_service.add_loyalty_points(1, 50)
        
        mock_customer.add_loyalty_points.assert_called_once_with(50)
        self.mock_customer_repo.save.assert_called_once_with(mock_customer)

    def test_redeem_loyalty_points(self):        
        mock_customer = MagicMock(spec=Customer)
        self.mock_customer_repo.get_by_id.return_value = mock_customer
        
        self.customer_service.redeem_loyalty_points(1, 30)
        
        mock_customer.redeem_loyalty_points.assert_called_once_with(30)
        self.mock_customer_repo.save.assert_called_once_with(mock_customer)

    def test_add_loyalty_points_customer_not_found(self):        
        self.mock_customer_repo.get_by_id.return_value = None
        self.customer_service.add_loyalty_points(1, 50)
        self.mock_customer_repo.save.assert_not_called()

    def test_upgrade_membership_to_gold(self):        
        mock_customer = MagicMock(spec=Customer)
        mock_customer.membership_tier = MembershipTier.SILVER
        self.mock_customer_repo.get_by_id.return_value = mock_customer
        
        self.mock_reporting_service.get_customer_lifetime_value.return_value = 1200.00
        
        updated = self.customer_service.upgrade_membership(1)
        
        self.mock_reporting_service.get_customer_lifetime_value.assert_called_with(1)
        mock_customer.update_membership.assert_called_once_with(MembershipTier.GOLD)
        self.mock_customer_repo.save.assert_called_once_with(mock_customer)
        self.assertTrue(updated)

    def test_upgrade_membership_to_silver(self):        
        mock_customer = MagicMock(spec=Customer)
        mock_customer.membership_tier = MembershipTier.STANDARD
        self.mock_customer_repo.get_by_id.return_value = mock_customer
        
        self.mock_reporting_service.get_customer_lifetime_value.return_value = 550.00
        
        updated = self.customer_service.upgrade_membership(1)
        
        mock_customer.update_membership.assert_called_once_with(MembershipTier.SILVER)
        self.mock_customer_repo.save.assert_called_once_with(mock_customer)
        self.assertTrue(updated)

    def test_upgrade_membership_no_upgrade(self):        
        mock_customer = MagicMock(spec=Customer)
        mock_customer.membership_tier = MembershipTier.STANDARD
        self.mock_customer_repo.get_by_id.return_value = mock_customer
        
        self.mock_reporting_service.get_customer_lifetime_value.return_value = 150.00
        
        updated = self.customer_service.upgrade_membership(1)
        
        mock_customer.update_membership.assert_not_called()
        self.mock_customer_repo.save.assert_not_called()
        self.assertFalse(updated)

    def test_upgrade_membership_no_reporting_service(self):
        service_no_report = CustomerService(
            self.mock_customer_repo, self.mock_notification_service
        )
        
        with self.assertRaises(RuntimeError) as context:
            service_no_report.upgrade_membership(1)
        self.assertIn("ReportingService is not injected", str(context.exception))

    def test_get_top_customers(self):
        mock_cust_1 = MagicMock(spec=Customer, customer_id=1)
        mock_cust_2 = MagicMock(spec=Customer, customer_id=2)
        mock_cust_3 = MagicMock(spec=Customer, customer_id=3)
        
        self.mock_customer_repo.list_all.return_value = [mock_cust_1, mock_cust_2, mock_cust_3]
        
        def ltv_side_effect(customer_id):
            if customer_id == 1:
                return 500.0
            if customer_id == 2:
                return 1000.0
            if customer_id == 3:
                return 100.0
        self.mock_reporting_service.get_customer_lifetime_value.side_effect = ltv_side_effect

        top_customers = self.customer_service.get_top_customers(limit=2)

        self.mock_reporting_service.get_customer_lifetime_value.assert_has_calls([
            call(1), call(2), call(3)
        ])
        
        expected_list = [
            (2, 1000.0),
            (1, 500.0)
        ]
        self.assertEqual(top_customers, expected_list)

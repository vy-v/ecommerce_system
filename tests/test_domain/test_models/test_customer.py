import unittest
from domain.models.customer import Customer
from domain.value_objects.email import Email
from domain.value_objects.phone_number import PhoneNumber
from domain.value_objects.address import Address
from domain.value_objects.loyalty_points import LoyaltyPoints
from domain.enums.membership_tier import MembershipTier


class TestCustomer(unittest.TestCase):
    def setUp(self):
        self.email = Email("test@example.com")
        self.phone = PhoneNumber("+84123456789")
        self.address = Address("123 Street", "Hanoi", "10000")
        self.points = LoyaltyPoints(50)
        self.customer = Customer(
            1,
            "Alice",
            self.email,
            MembershipTier.BRONZE,
            self.phone,
            self.address,
            self.points,
        )

    def test_valid_customer(self):
        self.assertEqual(self.customer.customer_id, 1)
        self.assertEqual(self.customer.name, "Alice")
        self.assertEqual(self.customer.email.value, "test@example.com")
        self.assertEqual(self.customer.membership_tier, MembershipTier.BRONZE)
        self.assertEqual(self.customer.phone.number, "+84123456789")
        self.assertEqual(self.customer.address.city, "Hanoi")
        self.assertEqual(self.customer.loyalty_points.points, 50)
        self.assertEqual(self.customer.order_history, [])
        
    def test_invalid_name(self):
        with self.assertRaises(ValueError):
            Customer(2, "   ", self.email, MembershipTier.SILVER, self.phone, self.address, LoyaltyPoints(0))
        with self.assertRaises(ValueError):
            Customer(3, "", self.email, MembershipTier.SILVER, self.phone, self.address, LoyaltyPoints(0))

    def test_add_order(self):
        self.customer.add_order(101)
        self.customer.add_order(102)
        self.assertEqual(self.customer.order_history, [101, 102])
    
    def test_add_loyalty_points(self):
        self.customer.add_loyalty_points(20)
        self.assertEqual(self.customer.loyalty_points.points, 70)

    def test_add_negative_loyalty_points(self):
        with self.assertRaises(ValueError):
            self.customer.add_loyalty_points(-10)

    def test_redeem_loyalty_points(self):
        self.customer.redeem_loyalty_points(30)
        self.assertEqual(self.customer.loyalty_points.points, 20)

    def test_redeem_negative_points(self):
        with self.assertRaises(ValueError):
            self.customer.redeem_loyalty_points(-5)

    def test_invalid_redeem_loyalty_points(self):
        with self.assertRaises(ValueError):
            self.customer.redeem_loyalty_points(100)
        self.assertEqual(self.customer.loyalty_points.points, 50)

    def test_update_membership(self):
        self.customer.update_membership(MembershipTier.GOLD)
        self.assertEqual(self.customer.membership_tier, MembershipTier.GOLD)


import unittest
from decimal import Decimal

from domain.value_objects.money import Money
from domain.value_objects.discount import Discount


class TestDiscount(unittest.TestCase):

    def setUp(self):
        self.base_price = Money(Decimal("100.00"), "USD")

    def test_valid_discount(self):
        discount = Discount(percentage=15.5)
        self.assertEqual(discount.percentage, Decimal("15.5"))
        self.assertIsInstance(discount.percentage, Decimal)

    def test_percentage_too_low(self):
        with self.assertRaises(ValueError) as context:
            Discount(percentage=-0.1)
        self.assertEqual(str(context.exception), "Discount percentage must be between 0 and 100.")

    def test_percentage_too_high(self):
        with self.assertRaises(ValueError) as context:
            Discount(percentage=100.1)
        self.assertEqual(str(context.exception), "Discount percentage must be between 0 and 100.")

    def test_valid_boundaries(self):
        try:
            discount_zero = Discount(percentage=0)
            discount_full = Discount(percentage=100)
            self.assertEqual(discount_zero.percentage, Decimal("0"))
            self.assertEqual(discount_full.percentage, Decimal("100"))
        except ValueError:
            self.fail("Discount creation failed unexpectedly at boundaries (0 or 100).")

    def test_percentage_property_is_read_only(self):
        discount = Discount(percentage=10)
        with self.assertRaises(AttributeError):
            discount.percentage = 20

    def test_calculate_amount(self):
        discount_10_percent = Discount(percentage=10)
        discount_25_5_percent = Discount(percentage=25.5)
        
        amount_10 = discount_10_percent.calculate_amount(self.base_price)
        expected_10 = Money(Decimal("10.00"), "USD")
        self.assertEqual(amount_10, expected_10)

        amount_25_5 = discount_25_5_percent.calculate_amount(self.base_price)
        expected_25_5 = Money(Decimal("25.50"), "USD")
        self.assertEqual(amount_25_5, expected_25_5)

    def test_calculate_amount_currency(self):
        price_eur = Money(Decimal("200.00"), "EUR")
        discount_50 = Discount(percentage=50)
        amount = discount_50.calculate_amount(price_eur)
        
        expected = Money(Decimal("100.00"), "EUR")
        self.assertEqual(amount, expected)
        self.assertEqual(amount.currency, "EUR")

    def test_apply_discount(self):
        discount_10_percent = Discount(percentage=10)
        discount_75_percent = Discount(percentage=75)
        
        final_price_10 = discount_10_percent.apply(self.base_price)
        expected_90 = Money(Decimal("90.00"), "USD")
        self.assertEqual(final_price_10, expected_90)
        
        final_price_75 = discount_75_percent.apply(self.base_price)
        expected_25 = Money(Decimal("25.00"), "USD")
        self.assertEqual(final_price_75, expected_25)

    def test_apply_discount_edge_cases(self):
        discount_zero = Discount(percentage=0)
        discount_full = Discount(percentage=100)
        
        final_price_zero = discount_zero.apply(self.base_price)
        self.assertEqual(final_price_zero, self.base_price)
        final_price_full = discount_full.apply(self.base_price)
        expected_free = Money(Decimal("0.00"), "USD")
        self.assertEqual(final_price_full, expected_free)


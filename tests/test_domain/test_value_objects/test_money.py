import unittest
from decimal import Decimal
from domain.value_objects.money import Money

class TestMoney(unittest.TestCase):

    def setUp(self):
        self.money_100_usd = Money(Decimal("100.00"), "USD")
        self.money_50_usd = Money(Decimal("50.00"), "USD")
        self.money_25_eur = Money(Decimal("25.00"), "EUR")

    def test_valid_decimal(self):
        self.assertEqual(self.money_100_usd.amount, Decimal("100.00"))
        self.assertEqual(self.money_100_usd.currency, "USD")

    def test_valid_float(self):
        money_float = Money(75.50, "USD")
        self.assertEqual(money_float.amount, Decimal("75.50"))
        self.assertIsInstance(money_float.amount, Decimal)

    def test_valid_default_currency(self):
        money_default = Money(100)
        self.assertEqual(money_default.currency, "USD")

    def test_valid_quantizes_and_rounds_up(self):
        money_long = Money(123.456, "USD")
        self.assertEqual(money_long.amount, Decimal("123.46"))

    def test_valid_quantizes_and_rounds_down(self):
        money_long = Money(123.454, "USD")
        self.assertEqual(money_long.amount, Decimal("123.45"))
        
    def test_valid_zero(self):
        money_zero = Money(0, "USD")
        self.assertEqual(money_zero.amount, Decimal("0.00"))

    def test_negative_amount(self):
        with self.assertRaises(ValueError) as context:
            Money(-50.00, "USD")
        self.assertEqual(str(context.exception), "Money amount cannot be negative.")

    def test_properties_are_read_only(self):
        with self.assertRaises(AttributeError):
            self.money_100_usd.amount = 200
        with self.assertRaises(AttributeError):
            self.money_100_usd.currency = "EUR"

    def test_addition(self):
        result = self.money_100_usd + self.money_50_usd
        expected = Money(Decimal("150.00"), "USD")
        self.assertEqual(result, expected)

    def test_addition_different_currencies(self):
        with self.assertRaises(ValueError) as context:
            self.money_100_usd + self.money_25_eur
        self.assertEqual(str(context.exception), "Cannot add amounts with different currencies.")

    def test_subtraction(self):
        result = self.money_100_usd - self.money_50_usd
        expected = Money(Decimal("50.00"), "USD")
        self.assertEqual(result, expected)

    def test_subtraction_different_currencies(self):
        with self.assertRaises(ValueError) as context:
            self.money_100_usd - self.money_25_eur
        self.assertEqual(str(context.exception), "Cannot subtract amounts with different currencies.")

    def test_subtraction_negative(self):
        result = self.money_50_usd - self.money_100_usd
        expected = Money(Decimal("0.00"), "USD")
        self.assertEqual(result, expected)

    def test_multiplication(self):
        result = self.money_100_usd * 2.5
        
        expected = Money(Decimal("250.00"), "USD")
        self.assertEqual(result, expected)

    def test_multiplication_rounding(self):
        money_to_multiply = Money(Decimal("10.10"), "USD")
        result = money_to_multiply * 0.333  
        expected = Money(Decimal("3.36"), "USD")
        self.assertEqual(result, expected)

    
    def test_equality_and_inequality(self):
        money_1 = Money(100, "USD")
        money_2 = Money(100, "USD")
        money_diff_amount = Money(99, "USD")
        money_diff_currency = Money(100, "EUR")
        
        self.assertEqual(money_1, money_2)
        self.assertNotEqual(money_1, money_diff_amount)
        self.assertNotEqual(money_1, money_diff_currency)
        self.assertNotEqual(money_1, "100 USD")
        self.assertNotEqual(money_1, 100)



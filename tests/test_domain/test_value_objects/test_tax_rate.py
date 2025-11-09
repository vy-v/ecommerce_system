import unittest
from domain.value_objects.tax_rate import TaxRate


class TestTaxRate(unittest.TestCase):

    def test_valid(self):
        rate_val = 7.5
        try:
            tax_rate = TaxRate(rate_val)
            self.assertEqual(tax_rate.rate, rate_val)
            self.assertIsInstance(tax_rate.rate, float)
        except ValueError:
            self.fail(f"TaxRate creation failed unexpectedly for rate: {rate_val}")

    def test_valid_zero(self):
        rate_val = 0.0
        try:
            tax_rate = TaxRate(rate_val)
            self.assertEqual(tax_rate.rate, rate_val)
        except ValueError:
            self.fail(f"TaxRate creation failed unexpectedly for rate: {rate_val}")

    def test_negative_rate(self):
        rate_val = -5.0
        with self.assertRaises(ValueError) as context:
            TaxRate(rate_val)
        self.assertEqual(str(context.exception), "Tax rate cannot be negative")

    def test_property_is_read_only(self):
        tax_rate = TaxRate(10.0)
        with self.assertRaises(AttributeError):
            tax_rate.rate = 5.0


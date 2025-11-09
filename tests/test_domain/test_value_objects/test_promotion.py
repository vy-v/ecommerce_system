import unittest
from domain.value_objects.promotion_code import PromotionCode


class TestPromotionCode(unittest.TestCase):

    def test_valid_uppercase(self):
        code_str = "SUMMER25"
        try:
            promo_code = PromotionCode(code_str)
            self.assertEqual(promo_code.value, "SUMMER25")
        except ValueError:
            self.fail(f"PromotionCode creation failed unexpectedly for {code_str}")

    def test_converts_to_uppercase(self):
        code_str = "winter10"
        promo_code = PromotionCode(code_str)
        self.assertEqual(promo_code.value, "WINTER10")

    def test_valid_min_length(self):
        code_str = "SALE5"
        try:
            promo_code = PromotionCode(code_str)
            self.assertEqual(promo_code.value, "SALE5")
        except ValueError:
            self.fail(f"PromotionCode creation failed unexpectedly for {code_str}")

    def test_valid_max_length(self):
        code_str = "BLACKFRIDAY2025EXTRA"
        try:
            promo_code = PromotionCode(code_str)
            self.assertEqual(promo_code.value, "BLACKFRIDAY2025EXTRA")
        except ValueError:
            self.fail(f"PromotionCode creation failed unexpectedly for {code_str}")

    def test_invalid_short(self):
        code_str = "FOUR"
        with self.assertRaises(ValueError) as context:
            PromotionCode(code_str)
        self.assertEqual(str(context.exception), "Invalid promotion code format.")

    def test_invalid_long(self):
        code_str = "THISCODEISWAYTOOLONG21"
        with self.assertRaises(ValueError) as context:
            PromotionCode(code_str)
        self.assertEqual(str(context.exception), "Invalid promotion code format.")

    def test_invalid_chars(self):
        code_str = "SALE-10"
        with self.assertRaises(ValueError) as context:
            PromotionCode(code_str)
        self.assertEqual(str(context.exception), "Invalid promotion code format.")

    def test_invalid_chars_lowercase_and_special(self):
        code_str = "sale!"
        with self.assertRaises(ValueError) as context:
            PromotionCode(code_str)
        self.assertEqual(str(context.exception), "Invalid promotion code format.")

    def test_creation_fails_with_empty_string(self):
        code_str = ""
        with self.assertRaises(ValueError) as context:
            PromotionCode(code_str)
        self.assertEqual(str(context.exception), "Invalid promotion code format.")


    def test_none(self):
        with self.assertRaises(ValueError) as context:
            PromotionCode(None)
        self.assertEqual(str(context.exception), "Invalid promotion code format.")

    def test_property_is_read_only(self):
        promo_code = PromotionCode("VALIDCODE")
        with self.assertRaises(AttributeError):
            promo_code.value = "NEWCODE"


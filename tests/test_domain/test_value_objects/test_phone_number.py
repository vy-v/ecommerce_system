import unittest
from domain.value_objects.phone_number import PhoneNumber


class TestPhoneNumber(unittest.TestCase):    
    def test_valid_plus(self):
        num_str = "+1234567890"
        try:
            phone = PhoneNumber(num_str)
            self.assertEqual(phone.number, num_str)
        except ValueError:
            self.fail(f"PhoneNumber creation failed unexpectedly for {num_str}")

    def test_valid_no_plus(self):
        num_str = "1234567890"
        try:
            phone = PhoneNumber(num_str)
            self.assertEqual(phone.number, num_str)
        except ValueError:
            self.fail(f"PhoneNumber creation failed unexpectedly for {num_str}")

    def test_valid_boundary_7(self):
        num_str = "1234567"
        try:
            phone = PhoneNumber(num_str)
            self.assertEqual(phone.number, num_str)
        except ValueError:
            self.fail(f"PhoneNumber creation failed unexpectedly for {num_str}")

    def test_valid_boundary_15(self):
        num_str = "123456789012345"
        try:
            phone = PhoneNumber(num_str)
            self.assertEqual(phone.number, num_str)
        except ValueError:
            self.fail(f"PhoneNumber creation failed unexpectedly for {num_str}")
    
    def test_valid_local(self):
        num_str = "555-1234"
        try:
            phone = PhoneNumber(num_str)
            self.assertEqual(phone.number, num_str)
        except ValueError:
            self.fail(f"PhoneNumber creation failed unexpectedly for {num_str}")
    
    def test_invalid_short(self):
        num_str = "123456"
        with self.assertRaises(ValueError) as context:
            PhoneNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid phone number: {num_str}")

    def test_invalid_long(self):
        num_str = "1234567890123456"
        with self.assertRaises(ValueError) as context:
            PhoneNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid phone number: {num_str}")

    def test_invalid_chars(self):
        num_str = "123-ABC-456"
        with self.assertRaises(ValueError) as context:
            PhoneNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid phone number: {num_str}")

    def test_invalid_formatted_string(self):
        num_str = "(123) 456-7890"
        with self.assertRaises(ValueError) as context:
            PhoneNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid phone number: {num_str}")

    def test_empty_string(self):
        num_str = ""
        with self.assertRaises(ValueError) as context:
            PhoneNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid phone number: {num_str}")

    def test_none(self):
        with self.assertRaises(TypeError):
            PhoneNumber(None)
    
    def test_property_is_read_only(self):
        phone = PhoneNumber("1234567")
        with self.assertRaises(AttributeError):
            phone.number = "7654321"


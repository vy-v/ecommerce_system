import unittest
from domain.value_objects.tracking_number import TrackingNumber


class TestTrackingNumber(unittest.TestCase):

    def test_valid_caps_and_digits(self):
        num_str = "1Z9999W999999999"
        try:
            tracking_num = TrackingNumber(num_str)
            self.assertEqual(tracking_num.value, num_str)
        except ValueError:
            self.fail(f"TrackingNumber creation failed unexpectedly for {num_str}")

    def test_valid_min_length(self):
        num_str = "A1B2C3D4"
        try:
            tracking_num = TrackingNumber(num_str)
            self.assertEqual(tracking_num.value, num_str)
        except ValueError:
            self.fail(f"TrackingNumber creation failed unexpectedly for {num_str}")

    def test_valid_max_length(self):
        num_str = "ABCDEFGHIJKLMNOPQRST"
        try:
            tracking_num = TrackingNumber(num_str)
            self.assertEqual(tracking_num.value, num_str)
        except ValueError:
            self.fail(f"TrackingNumber creation failed unexpectedly for {num_str}")

    def test_invalid_short(self):
        num_str = "1234567" 
        with self.assertRaises(ValueError) as context:
            TrackingNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid tracking number format: {num_str}")

    def test_invalid_long(self):
        num_str = "123456789012345678901" 
        with self.assertRaises(ValueError) as context:
            TrackingNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid tracking number format: {num_str}")

    def test_invalid_lowercase_chars(self):
        num_str = "abc123456"
        with self.assertRaises(ValueError) as context:
            TrackingNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid tracking number format: {num_str}")

    def test_invalid_special_chars(self):
        num_str = "12345-67890"
        with self.assertRaises(ValueError) as context:
            TrackingNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid tracking number format: {num_str}")

    def test_empty_string(self):
        num_str = ""
        with self.assertRaises(ValueError) as context:
            TrackingNumber(num_str)
        self.assertEqual(str(context.exception), f"Invalid tracking number format: {num_str}")

    def test_with_none(self):
        with self.assertRaises(TypeError):
            TrackingNumber(None)

    def test_property_is_read_only(self):
        tracking_num = TrackingNumber("VALID12345")
        with self.assertRaises(AttributeError):
            tracking_num.value = "NEWVALUE123"



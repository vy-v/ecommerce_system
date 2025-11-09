import unittest
from domain.value_objects.email import Email


class TestEmail(unittest.TestCase):

    def test_valid_email(self):
        valid_email_str = "test.user@example.com"
        try:
            email = Email(valid_email_str)
            self.assertEqual(email.value, valid_email_str)
        except ValueError:
            self.fail(f"Email creation failed unexpectedly for valid email: {valid_email_str}")

    def test_valid_email_subdomain(self):
        email_str = "contact@sales.company.org"
        try:
            email = Email(email_str)
            self.assertEqual(email.value, email_str)
        except ValueError:
            self.fail(f"Email creation failed unexpectedly for valid email: {email_str}")

    def test_invalid_format_at(self):
        invalid_email_str = "myemail.com"
        with self.assertRaises(ValueError) as context:
            Email(invalid_email_str)
        self.assertEqual(str(context.exception), f"Invalid email: {invalid_email_str}")

    def test_invalid_format_dot(self):
        invalid_email_str = "myemail@company"
        with self.assertRaises(ValueError) as context:
            Email(invalid_email_str)
        self.assertEqual(str(context.exception), f"Invalid email: {invalid_email_str}")

    def test_empty_string(self):
        with self.assertRaises(ValueError) as context:
            Email("")
        self.assertEqual(str(context.exception), "Invalid email: ")

    def test_none(self):
        with self.assertRaises(TypeError):
            Email(None)

    def test_property_is_read_only(self):
        email = Email("test@example.com")
        with self.assertRaises(AttributeError):
            email.value = "new@example.com"


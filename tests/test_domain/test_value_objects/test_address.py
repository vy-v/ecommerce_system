import unittest
from domain.value_objects.address import Address

class TestAddress(unittest.TestCase):

    def setUp(self):
        self.street = "123 Main St"
        self.city = "Anytown"
        self.zip_code = "12345"

    def test_valid_address(self):
        try:
            address = Address(
                street=self.street,
                city=self.city,
                zip_code=self.zip_code
            )
            self.assertEqual(address.street, self.street)
            self.assertEqual(address.city, self.city)
            self.assertEqual(address.zip_code, self.zip_code)
            
        except ValueError:
            self.fail("Address creation failed unexpectedly with valid data.")

    def test_empty_street(self):
        with self.assertRaises(ValueError) as context:
            Address(street="", city=self.city, zip_code=self.zip_code)
        self.assertEqual(str(context.exception), "Address fields cannot be empty.")

    def test_empty_city(self):
        with self.assertRaises(ValueError) as context:
            Address(street=self.street, city="", zip_code=self.zip_code)
        self.assertEqual(str(context.exception), "Address fields cannot be empty.")

    def test_empty_zip_code(self):
        with self.assertRaises(ValueError) as context:
            Address(street=self.street, city=self.city, zip_code="")
        self.assertEqual(str(context.exception), "Address fields cannot be empty.")

    def test_none_street(self):
        with self.assertRaises(ValueError) as context:
            Address(street=None, city=self.city, zip_code=self.zip_code)
        self.assertEqual(str(context.exception), "Address fields cannot be empty.")

    def test_properties_read_only(self):
        address = Address(self.street, self.city, self.zip_code)
        with self.assertRaises(AttributeError):
            address.street = "456 New St"
        with self.assertRaises(AttributeError):
            address.city = "New City"
        with self.assertRaises(AttributeError):
            address.zip_code = "98765"


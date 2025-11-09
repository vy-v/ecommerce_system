import unittest
from unittest.mock import MagicMock

from domain.value_objects.email import Email
from domain.models.supplier import Supplier


class TestSupplier(unittest.TestCase):
    def setUp(self):
        self.mock_email = MagicMock(spec=Email)
        self.mock_email.value = "contact@acme.com"
        self.supplier = Supplier(
            supplier_id=1,
            name="  Acme Corp  ",  
            email=self.mock_email,
            reliability_score=4.5
        )

    def test_valid_supplier(self):
        self.assertEqual(self.supplier.supplier_id, 1)
        self.assertEqual(self.supplier.name, "Acme Corp")  
        self.assertEqual(self.supplier.email, self.mock_email)
        self.assertEqual(self.supplier.reliability_score, 4.5)

    def test_empty_name(self):
        with self.assertRaises(ValueError) as context:
            Supplier(2, "", self.mock_email, 4.0)
        self.assertEqual(str(context.exception), "Supplier name cannot be empty.")

    def test_whitespace_name(self):
        with self.assertRaises(ValueError) as context:
            Supplier(2, "   ", self.mock_email, 4.0)
        self.assertEqual(str(context.exception), "Supplier name cannot be empty.")

    def test_score_too_low(self):
        with self.assertRaises(ValueError) as context:
            Supplier(2, "Test Inc", self.mock_email, -0.1)
        self.assertEqual(str(context.exception), "Reliability score must be between 0 and 5.")

    def test_score_too_high(self):
        with self.assertRaises(ValueError) as context:
            Supplier(2, "Test Inc", self.mock_email, 5.1)
        self.assertEqual(str(context.exception), "Reliability score must be between 0 and 5.")

    def test_creation_at_boundaries(self):
        supplier_zero = Supplier(2, "Low Co", self.mock_email, 0)
        self.assertEqual(supplier_zero.reliability_score, 0)
        
        supplier_five = Supplier(3, "High Co", self.mock_email, 5)
        self.assertEqual(supplier_five.reliability_score, 5)

    def test_update_reliability_score(self):
        self.assertEqual(self.supplier.reliability_score, 4.5)
        self.supplier.update_reliability_score(3.0)
        self.assertEqual(self.supplier.reliability_score, 3.0)

    def test_update_reliability_score_too_low(self):
        with self.assertRaises(ValueError) as context:
            self.supplier.update_reliability_score(-1.0)
        self.assertEqual(str(context.exception), "Reliability score must be between 0 and 5.")
        self.assertEqual(self.supplier.reliability_score, 4.5) 

    def test_update_reliability_score_too_high(self):
        with self.assertRaises(ValueError) as context:
            self.supplier.update_reliability_score(5.01)
        self.assertEqual(str(context.exception), "Reliability score must be between 0 and 5.")
        self.assertEqual(self.supplier.reliability_score, 4.5)
        
    def test_update_reliability_score_at_boundaries(self):
        self.supplier.update_reliability_score(0)
        self.assertEqual(self.supplier.reliability_score, 0)
        
        self.supplier.update_reliability_score(5)
        self.assertEqual(self.supplier.reliability_score, 5)

    def test_repr(self):
        rep_str = repr(self.supplier)
        self.assertIn("Supplier(id=1", rep_str)
        self.assertIn("name='Acme Corp'", rep_str)
        self.assertIn("email='contact@acme.com'", rep_str) 
        self.assertIn("reliability=4.5", rep_str)


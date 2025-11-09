import unittest
from domain.value_objects.weight import Weight


class TestWeight(unittest.TestCase):

    def setUp(self):
        self.weight_10_kg = Weight(10.0)
        self.weight_5_5_kg = Weight(5.5)

    def test_valid(self):
        self.assertEqual(self.weight_10_kg.kilograms, 10.0)
        self.assertIsInstance(self.weight_10_kg.kilograms, float)

    def test_valid_zero(self):
        weight_zero = Weight(0.0)
        self.assertEqual(weight_zero.kilograms, 0.0)

    def test_invalid_negative_weight(self):
        with self.assertRaises(ValueError) as context:
            Weight(-5.0)
        self.assertEqual(str(context.exception), "Weight cannot be negative")

    def test_property_is_read_only(self):
        with self.assertRaises(AttributeError):
            self.weight_10_kg.kilograms = 15.0

    def test_addition(self):
        result = self.weight_10_kg + self.weight_5_5_kg
        self.assertIsInstance(result, Weight)
        self.assertAlmostEqual(result.kilograms, 15.5)
        
        self.assertEqual(self.weight_10_kg.kilograms, 10.0)
        self.assertEqual(self.weight_5_5_kg.kilograms, 5.5)

    def test_addition_unsupported_type(self):
        with self.assertRaises(TypeError):
            self.weight_10_kg + 10 
        with self.assertRaises(TypeError):
            self.weight_10_kg + "5.0" 

    def test_multiplication_float(self):
        result = self.weight_10_kg * 2.5
        
        self.assertIsInstance(result, Weight)
        self.assertAlmostEqual(result.kilograms, 25.0)
        self.assertEqual(self.weight_10_kg.kilograms, 10.0)

    def test_multiplication_int(self):
        result = self.weight_10_kg * 3
        
        self.assertIsInstance(result, Weight)
        self.assertAlmostEqual(result.kilograms, 30.0)

    def test_multiplication_unsupported_type(self):
        with self.assertRaises(TypeError):
            self.weight_10_kg * "3" 
        with self.assertRaises(TypeError):
            self.weight_10_kg * self.weight_5_5_kg 


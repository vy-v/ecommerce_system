import unittest
from domain.value_objects.loyalty_points import LoyaltyPoints


class TestLoyaltyPoints(unittest.TestCase):

    def setUp(self):
        self.points_100 = LoyaltyPoints(100)
        self.points_50 = LoyaltyPoints(50)

    def test_valid(self):
        self.assertEqual(self.points_100.points, 100)

    def test_valid_zero(self):
        points_zero = LoyaltyPoints(0)
        self.assertEqual(points_zero.points, 0)

    def test_negative_points(self):
        with self.assertRaises(ValueError) as context:
            LoyaltyPoints(-10)
        self.assertEqual(str(context.exception), "Loyalty points cannot be negative.")

    def test_points_property_is_read_only(self):
        with self.assertRaises(AttributeError):
            self.points_100.points = 200

    def test_addition(self):
        result = self.points_100 + 25
        self.assertIsInstance(result, LoyaltyPoints)
        self.assertEqual(result.points, 125)
        self.assertEqual(self.points_100.points, 100)

    def test_addition_loyalty_points(self):
        result = self.points_100 + self.points_50
        self.assertIsInstance(result, LoyaltyPoints)
        self.assertEqual(result.points, 150)
        self.assertEqual(self.points_100.points, 100)
        self.assertEqual(self.points_50.points, 50)

    def test_addition_unsupported_type(self):
        with self.assertRaises(TypeError):
            self.points_100 + 10.5
        with self.assertRaises(TypeError):
            self.points_100 + "50" 

    def test_subtraction(self):
        result = self.points_100 - 40
        self.assertIsInstance(result, LoyaltyPoints)
        self.assertEqual(result.points, 60)
        self.assertEqual(self.points_100.points, 100)

    def test_subtraction_loyalty_points(self):
        result = self.points_100 - self.points_50
        self.assertIsInstance(result, LoyaltyPoints)
        self.assertEqual(result.points, 50)

    def test_subtraction_negative(self):
        result_int = self.points_50 - 100
        self.assertEqual(result_int.points, 0)
        
        result_obj = self.points_50 - self.points_100
        self.assertEqual(result_obj.points, 0)

    def test_subtraction_unsupported_type(self):
        with self.assertRaises(TypeError):
            self.points_100 - 10.5  
        with self.assertRaises(TypeError):
            self.points_100 - "50" 

    def test_less_comparison(self):
        self.assertTrue(self.points_50 < 100)
        self.assertFalse(self.points_100 < 50)
        self.assertFalse(self.points_100 < 100)
        
        self.assertTrue(self.points_50 < self.points_100)
        self.assertFalse(self.points_100 < self.points_50)
        self.assertFalse(self.points_100 < self.points_100)

    def test_less_unsupported_type(self):
        with self.assertRaises(TypeError):
            self.points_100 < 10.5

    def test_greater_comparison(self):
        self.assertTrue(self.points_100 >= 50)
        self.assertTrue(self.points_100 >= 100)
        self.assertFalse(self.points_50 >= 100)
        
        self.assertTrue(self.points_100 >= self.points_50)
        self.assertTrue(self.points_100 >= self.points_100)
        self.assertFalse(self.points_50 >= self.points_100)

    def test_greater_unsupported_type(self):
        with self.assertRaises(TypeError):
            self.points_100 >= 10.5


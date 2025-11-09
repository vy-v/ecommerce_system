import unittest
from unittest.mock import MagicMock
from decimal import Decimal
from domain.value_objects.money import Money
from domain.value_objects.category import Category
from domain.value_objects.weight import Weight
from domain.models.product import Product


class TestProduct(unittest.TestCase):

    def setUp(self):
        self.mock_price = MagicMock(spec=Money)
        self.mock_price.amount = Decimal("999.99")
        self.mock_price.currency = "USD"
        self.mock_category = MagicMock(spec=Category)
        self.mock_category.name = "Electronics"
        self.mock_weight = MagicMock(spec=Weight)
        self.product = Product(
            product_id=1,
            name="  Laptop Pro  ",  
            price=self.mock_price,
            quantity_available=10,
            category=self.mock_category,
            weight=self.mock_weight,
            supplier_id=50
        )

    def test_valid_product(self):
        self.assertEqual(self.product.product_id, 1)
        self.assertEqual(self.product.name, "Laptop Pro") 
        self.assertEqual(self.product.price, self.mock_price)
        self.assertEqual(self.product.quantity_available, 10)
        self.assertEqual(self.product.category, self.mock_category)
        self.assertEqual(self.product.weight, self.mock_weight)
        self.assertEqual(self.product.supplier_id, 50)
        self.assertTrue(self.product.discount_eligible)

    def test_empty_name(self):
        with self.assertRaises(ValueError) as context:
            Product(1, "", self.mock_price, 10, self.mock_category, self.mock_weight, 50)
        self.assertEqual(str(context.exception), "Product name cannot be empty.")

    def test_whitespace_name(self):
        with self.assertRaises(ValueError) as context:
            Product(1, "   ", self.mock_price, 10, self.mock_category, self.mock_weight, 50)
        self.assertEqual(str(context.exception), "Product name cannot be empty.")

    def test_negative_quantity(self):
        with self.assertRaises(ValueError) as context:
            Product(1, "Test", self.mock_price, -1, self.mock_category, self.mock_weight, 50)
        self.assertEqual(str(context.exception), "Quantity cannot be negative.")

    def test_set_discount_eligible(self):
        self.assertTrue(self.product.discount_eligible)
        self.product.set_discount_eligible(False)
        self.assertFalse(self.product.discount_eligible)
        self.product.set_discount_eligible(True)
        self.assertTrue(self.product.discount_eligible)

    def test_has_stock_success(self):
        self.assertTrue(self.product.has_stock(1))
        self.assertTrue(self.product.has_stock(10))
        
    def test_has_stock_failure(self):
        self.assertFalse(self.product.has_stock(11))

    def test_has_stock_invalid_quantity(self):
        with self.assertRaises(ValueError) as context_zero:
            self.product.has_stock(0)
        self.assertEqual(str(context_zero.exception), "Quantity to check must be positive.")
        
        with self.assertRaises(ValueError) as context_neg:
            self.product.has_stock(-1)
        self.assertEqual(str(context_neg.exception), "Quantity to check must be positive.")

    def test_deduct_stock(self):
        self.product.deduct_stock(3)
        self.assertEqual(self.product.quantity_available, 7)
        
        self.product.deduct_stock(7)
        self.assertEqual(self.product.quantity_available, 0)

    def test_deduct_stock_not_enough_stock(self):
        with self.assertRaises(ValueError) as context:
            self.product.deduct_stock(11)
        self.assertEqual(str(context.exception), "Not enough stock for Laptop Pro.")
        self.assertEqual(self.product.quantity_available, 10) # Stock unchanged

    def test_deduct_stock_invalid_quantity(self):
        with self.assertRaises(ValueError) as context:
            self.product.deduct_stock(0)
        self.assertEqual(str(context.exception), "Quantity to check must be positive.")

    def test_restock_successful(self):
        self.product.restock(5)
        self.assertEqual(self.product.quantity_available, 15)

    def test_restock_fails_invalid_quantity(self):
        with self.assertRaises(ValueError) as context_zero:
            self.product.restock(0)
        self.assertEqual(str(context_zero.exception), "Quantity to restock must be positive.")
        with self.assertRaises(ValueError) as context_neg:
            self.product.restock(-5)
        self.assertEqual(str(context_neg.exception), "Quantity to restock must be positive.")

    def test_update_price_successful(self):
        new_price = MagicMock(spec=Money)
        new_price.amount = Decimal("1099.00")
        new_price.currency = "USD"
        
        self.product.update_price(new_price)
        self.assertEqual(self.product.price, new_price)

    def test_update_price_zero(self):
        zero_price = MagicMock(spec=Money)
        zero_price.amount = Decimal("0.00")
        
        self.product.update_price(zero_price)
        self.assertEqual(self.product.price, zero_price)

    def test_update_price_negative_price(self):
        negative_price = MagicMock(spec=Money)
        negative_price.amount = Decimal("-50.00")
        
        with self.assertRaises(ValueError) as context:
            self.product.update_price(negative_price)
        self.assertEqual(str(context.exception), "Price cannot be negative.")
        self.assertEqual(self.product.price, self.mock_price) 

    def test_repr(self):
        rep_str = repr(self.product)
        self.assertIn("Product(id=1", rep_str)
        self.assertIn("name='Laptop Pro'", rep_str)
        self.assertIn("price=999.99 USD", rep_str)
        self.assertIn("qty=10", rep_str)
        self.assertIn("category=Electronics", rep_str)
        self.assertIn("supplier=50", rep_str)


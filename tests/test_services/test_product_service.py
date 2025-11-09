import unittest
from unittest.mock import MagicMock, patch, call
from decimal import Decimal

from domain.models.product import Product
from domain.value_objects.money import Money
from domain.value_objects.category import Category
from domain.value_objects.weight import Weight
from services.inventory_service import InventoryService
from services.supplier_service import SupplierService
from repositories.interfaces.product_repository import ProductRepository
from services.product_service import ProductService


class TestProductService(unittest.TestCase):

    def setUp(self):
        self.mock_inventory_service = MagicMock(spec=InventoryService)
        self.mock_supplier_service = MagicMock(spec=SupplierService)
        self.mock_product_repo = MagicMock(spec=ProductRepository)
        
        self.service = ProductService(
            inventory_service=self.mock_inventory_service,
            supplier_service=self.mock_supplier_service,
            product_repo=self.mock_product_repo,
        )
        
        self.mock_price = MagicMock(spec=Money, amount=Decimal("100.00"))
        self.mock_category = MagicMock(spec=Category)
        self.mock_weight = MagicMock(spec=Weight)
        self.mock_product = MagicMock(
            spec=Product,
            product_id=1,
            supplier_id=50,
            quantity_available=10,
            price=self.mock_price
        )
        self.mock_product.name = "Test Product"

    def test_add_product(self):
        self.mock_product_repo.get_by_id.return_value = None
        self.mock_inventory_service.get_product.return_value = self.mock_product
        
        result = self.service.add_product(
            product_id=1,
            name="Test Product",
            price=self.mock_price,
            quantity=10,
            category=self.mock_category,
            weight=self.mock_weight,
            supplier_id=50
        )
        self.mock_product_repo.get_by_id.assert_called_once_with(1)
        self.mock_inventory_service.add_product.assert_called_once_with(
            1, "Test Product", self.mock_price, 10, self.mock_category, self.mock_weight, 50
        )
        self.mock_inventory_service.get_product.assert_called_once_with(1)
        
        self.mock_product_repo.save.assert_called_once_with(self.mock_product)
        
        self.assertEqual(result, self.mock_product)

    def test_add_product_invalid(self):
        self.mock_product_repo.get_by_id.return_value = self.mock_product
        
        with self.assertRaises(ValueError) as context:
            self.service.add_product(1, "Name", self.mock_price, 10, self.mock_category, self.mock_weight, 50)
            
        self.assertEqual(str(context.exception), "Product with ID 1 already exists")
        self.mock_inventory_service.add_product.assert_not_called()
        self.mock_product_repo.save.assert_not_called()

    def test_get_product(self):
        self.mock_product_repo.get_by_id.return_value = self.mock_product
        
        result = self.service.get_product(1)
        
        self.mock_product_repo.get_by_id.assert_called_once_with(1)
        self.assertEqual(result, self.mock_product)

    def test_get_products_by_category(self):        
        mock_cat_a = MagicMock(spec=Category)
        mock_cat_b = MagicMock(spec=Category)
        
        mock_prod_a1 = MagicMock(spec=Product, category=mock_cat_a)
        mock_prod_a2 = MagicMock(spec=Product, category=mock_cat_a)
        mock_prod_b1 = MagicMock(spec=Product, category=mock_cat_b)
        
        self.mock_product_repo.list_all.return_value = [mock_prod_a1, mock_prod_a2, mock_prod_b1]
        
        result = self.service.get_products_by_category(mock_cat_a)
        
        self.mock_product_repo.list_all.assert_called_once()
        self.assertEqual(len(result), 2)
        self.assertIn(mock_prod_a1, result)
        self.assertIn(mock_prod_a2, result)
        self.assertNotIn(mock_prod_b1, result)

    @patch('services.product_service.print')
    def test_update_product_price(self, mock_print):
        mock_new_price = MagicMock(spec=Money, amount=Decimal("120.00"))
        
        self.mock_product.price.amount = Decimal("100.00") 
        self.mock_product_repo.get_by_id.return_value = self.mock_product
        
        result = self.service.update_product_price(1, mock_new_price)
        
        self.assertTrue(result)
        self.mock_product.update_price.assert_called_once_with(mock_new_price)
        self.mock_product_repo.save.assert_called_once_with(self.mock_product)
        mock_print.assert_called_once_with("Updated Test Product price from $100.00 to $120.00")

    def test_update_product_price_not_found(self):
        self.mock_product_repo.get_by_id.return_value = None
        
        result = self.service.update_product_price(99, self.mock_price)
        
        self.assertFalse(result)
        self.mock_product_repo.save.assert_not_called()

    def test_get_low_stock_products(self):        
        mock_prod_low = MagicMock(spec=Product, quantity_available=5)
        mock_prod_exact = MagicMock(spec=Product, quantity_available=10)
        mock_prod_high = MagicMock(spec=Product, quantity_available=11)
        
        self.mock_product_repo.list_all.return_value = [mock_prod_low, mock_prod_exact, mock_prod_high]
        
        result = self.service.get_low_stock_products(threshold=10)
        
        self.assertEqual(len(result), 2)
        self.assertIn(mock_prod_low, result)
        self.assertIn(mock_prod_exact, result)

    @patch('services.product_service.print')
    def test_restock_product(self, mock_print):
        self.mock_product.quantity_available = 20 
        self.mock_product_repo.get_by_id.return_value = self.mock_product
        
        result = self.service.restock_product(1, 10, supplier_id=50)
        
        self.assertTrue(result)
        self.mock_inventory_service.restock_product.assert_called_once_with(1, 10)
        self.mock_product_repo.save.assert_called_once_with(self.mock_product)
        self.mock_supplier_service.notify_reorder.assert_not_called()
        mock_print.assert_called_with("Restocked Test Product by 10. New stock: 20")

    @patch('services.product_service.print')
    def test_restock_product_triggers_reorder(self, mock_print):
        self.mock_product.quantity_available = 4 
        self.mock_product_repo.get_by_id.return_value = self.mock_product
        
        result = self.service.restock_product(1, 2)
        
        self.assertTrue(result)
        self.mock_inventory_service.restock_product.assert_called_once_with(1, 2)
        self.mock_product_repo.save.assert_called_once_with(self.mock_product)
        self.mock_supplier_service.notify_reorder.assert_called_once_with([self.mock_product])

    @patch('services.product_service.print')
    def test_restock_product_not_found(self, mock_print):
        self.mock_product_repo.get_by_id.return_value = None
        
        result = self.service.restock_product(99, 10)
        
        self.assertFalse(result)
        mock_print.assert_called_once_with("Product not found")
        self.mock_inventory_service.restock_product.assert_not_called()

    @patch('services.product_service.print')
    def test_restock_product_supplier_mismatch(self, mock_print):
        self.mock_product_repo.get_by_id.return_value = self.mock_product
        
        result = self.service.restock_product(1, 10, supplier_id=99)
        self.assertFalse(result)
        mock_print.assert_called_once_with("Supplier mismatch")
        self.mock_inventory_service.restock_product.assert_not_called()

    def test_set_discount_eligible(self):        
        self.mock_product_repo.get_by_id.return_value = self.mock_product
        
        self.service.set_discount_eligible(1, False)
        
        self.mock_product.set_discount_eligible.assert_called_with(False)
        self.mock_product_repo.save.assert_called_with(self.mock_product)
        
        self.service.set_discount_eligible(1, True)
        self.mock_product.set_discount_eligible.assert_called_with(True)
        
        self.assertEqual(self.mock_product_repo.save.call_count, 2)


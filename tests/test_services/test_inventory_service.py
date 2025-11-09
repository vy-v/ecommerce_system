import unittest
from unittest.mock import MagicMock, patch, call
from datetime import datetime
from decimal import Decimal

from domain.models.product import Product
from domain.value_objects.money import Money
from domain.value_objects.category import Category
from domain.value_objects.weight import Weight
from repositories.interfaces.product_repository import ProductRepository

from services.inventory_service import InventoryService


class TestInventoryService(unittest.TestCase):

    def setUp(self):
        self.mock_product_repo = MagicMock(spec=ProductRepository)
        self.mock_price_1 = MagicMock(spec=Money, amount=Decimal("10.00"), currency="USD")
        self.mock_price_2 = MagicMock(spec=Money, amount=Decimal("25.50"), currency="USD")
        
        self.mock_product_1 = MagicMock(
            spec=Product,
            product_id=1,
            name="Laptop",
            price=self.mock_price_1,
            quantity_available=10
        )
        self.mock_product_2 = MagicMock(
            spec=Product,
            product_id=2,
            name="Mouse",
            price=self.mock_price_2,
            quantity_available=50
        )
        
        self.mock_product_repo.list_all.return_value = [self.mock_product_1, self.mock_product_2]
        self.inventory_service = InventoryService(self.mock_product_repo)
        self.mock_product_repo.list_all.reset_mock()
        self.inventory_service._inventory_logs = []

    def test_loads_products_from_repo(self):
        mock_repo = MagicMock(spec=ProductRepository)
        mock_p1 = MagicMock(spec=Product, product_id=1)
        mock_p2 = MagicMock(spec=Product, product_id=2)
        mock_repo.list_all.return_value = [mock_p1, mock_p2]
        
        service = InventoryService(mock_repo)
        mock_repo.list_all.assert_called_once()
        
        self.assertEqual(len(service._products), 2)
        self.assertEqual(service._products[1], mock_p1)
        self.assertEqual(service._products[2], mock_p2)

    @patch('services.inventory_service.Product')
    @patch('services.inventory_service.datetime')
    def test_add_product(self, mock_datetime, mock_Product):
        mock_now = datetime(2025, 1, 1, 12, 0, 0)
        mock_datetime.now.return_value = mock_now
        mock_new_product = MagicMock(spec=Product, product_id=3)
        mock_Product.return_value = mock_new_product
        mock_price = MagicMock(spec=Money)
        mock_category = MagicMock(spec=Category)
        mock_weight = MagicMock(spec=Weight)

        self.inventory_service.add_product(
            product_id=3,
            name="Keyboard",
            price=mock_price,
            quantity=100,
            category=mock_category,
            weight=mock_weight,
            supplier_id=5
        )

        mock_Product.assert_called_once_with(
            3, "Keyboard", mock_price, 100, mock_category, mock_weight, 5
        )
        self.assertEqual(self.inventory_service._products[3], mock_new_product)
        self.mock_product_repo.add.assert_called_once_with(mock_new_product)
        
        logs = self.inventory_service.get_inventory_logs()
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["product_id"], 3)
        self.assertEqual(logs[0]["quantity_change"], 100)
        self.assertEqual(logs[0]["reason"], "initial_stock")
        self.assertEqual(logs[0]["timestamp"], mock_now)

    def test_add_product_id_exists(self):
        with self.assertRaises(ValueError) as context:
            self.inventory_service.add_product(
                product_id=1,
                name="Duplicate Laptop",
                price=MagicMock(spec=Money),
                quantity=1,
                category=MagicMock(spec=Category),
                weight=MagicMock(spec=Weight),
                supplier_id=2
            )
        self.assertEqual(str(context.exception), "Product ID 1 already exists.")
        self.mock_product_repo.add.assert_not_called()

    def test_get_product(self):
        product = self.inventory_service.get_product(1)
        self.assertEqual(product, self.mock_product_1)

    def test_get_product_not_found(self):
        with self.assertRaises(ValueError) as context:
            self.inventory_service.get_product(999)
        self.assertEqual(str(context.exception), "Product ID 999 not found.")

    def test_list_products(self):
        products = self.inventory_service.list_products()
        self.assertEqual(len(products), 2)
        self.assertIn(self.mock_product_1, products)
        self.assertIn(self.mock_product_2, products)

    @patch('services.inventory_service.datetime')
    def test_restock_product(self, mock_datetime):        
        self.inventory_service.restock_product(1, 20)
        self.mock_product_1.restock.assert_called_once_with(20)
        self.mock_product_repo.add.assert_called_once_with(self.mock_product_1)
        logs = self.inventory_service.get_inventory_logs()
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["product_id"], 1)
        self.assertEqual(logs[0]["quantity_change"], 20)
        self.assertEqual(logs[0]["reason"], "restock")

    @patch('services.inventory_service.datetime')
    def test_update_stock_positive_change(self, mock_datetime):        
        self.inventory_service.update_stock(1, 15, "manual_count")
        
        self.mock_product_1.restock.assert_called_once_with(15)
        self.mock_product_1.deduct_stock.assert_not_called()
        
        self.mock_product_repo.add.assert_called_once_with(self.mock_product_1)
        logs = self.inventory_service.get_inventory_logs()
        self.assertEqual(logs[0]["reason"], "manual_count")

    @patch('services.inventory_service.datetime')
    def test_update_stock_negative_change(self, mock_datetime):        
        self.inventory_service.update_stock(2, -5, "damaged")
        self.mock_product_2.deduct_stock.assert_called_once_with(5)
        self.mock_product_2.restock.assert_not_called()

        self.mock_product_repo.add.assert_called_once_with(self.mock_product_2)
        logs = self.inventory_service.get_inventory_logs()
        self.assertEqual(logs[0]["product_id"], 2)
        self.assertEqual(logs[0]["quantity_change"], -5)
        self.assertEqual(logs[0]["reason"], "damaged")

    @patch('services.inventory_service.datetime')
    def test_deduct_stock(self, mock_datetime):        
        self.inventory_service.deduct_stock(1, 3)
        self.mock_product_1.deduct_stock.assert_called_once_with(3)
        
        self.mock_product_repo.add.assert_called_once_with(self.mock_product_1)
        
        logs = self.inventory_service.get_inventory_logs()
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["product_id"], 1)
        self.assertEqual(logs[0]["quantity_change"], -3)
        self.assertEqual(logs[0]["reason"], "deduct_stock")
        
    @patch('services.inventory_service.datetime')
    def test_update_price(self, mock_datetime):        
        mock_new_price = MagicMock(spec=Money)
        self.inventory_service.update_price(1, mock_new_price)
        
        self.mock_product_1.update_price.assert_called_once_with(mock_new_price)
        self.mock_product_repo.add.assert_called_once_with(self.mock_product_1)
        logs = self.inventory_service.get_inventory_logs()
        self.assertEqual(logs[0]["quantity_change"], 0)
        self.assertEqual(logs[0]["reason"], "price_update")

    @patch('services.inventory_service.Money')
    def test_total_inventory_value(self, mock_Money):
        mock_final_money = MagicMock()
        mock_Money.return_value = mock_final_money
        
        result = self.inventory_service.total_inventory_value()
        mock_Money.assert_called_once_with(Decimal("1375.00"), "USD")
        self.assertEqual(result, mock_final_money)

    @patch('services.inventory_service.Money')
    def test_total_inventory_value_empty(self, mock_Money):
        mock_empty_repo = MagicMock(spec=ProductRepository)
        mock_empty_repo.list_all.return_value = []
        empty_service = InventoryService(mock_empty_repo)
        
        mock_zero_money = MagicMock()
        mock_Money.return_value = mock_zero_money
        
        result = empty_service.total_inventory_value()
        
        mock_Money.assert_called_once_with(0, "USD")
        self.assertEqual(result, mock_zero_money)


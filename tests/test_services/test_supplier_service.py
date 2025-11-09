import unittest
from unittest.mock import MagicMock, call

from domain.models.product import Product
from domain.models.supplier import Supplier

from services.notification_service import NotificationService
from repositories.interfaces.supplier_repository import SupplierRepository
from services.supplier_service import SupplierService


class TestSupplierService(unittest.TestCase):

    def setUp(self):
        self.mock_notification_service = MagicMock(spec=NotificationService)
        self.mock_supplier_repo = MagicMock(spec=SupplierRepository)
        
        self.service = SupplierService(
            notification_service=self.mock_notification_service,
            supplier_repository=self.mock_supplier_repo,
        )
        
        self.mock_supplier = MagicMock(spec=Supplier, supplier_id=50)

    def test_register_supplier(self):
        self.service.register_supplier(self.mock_supplier)
        
        self.mock_supplier_repo.add.assert_called_once_with(self.mock_supplier)

    def test_get_supplier(self):
        self.mock_supplier_repo.get_by_id.return_value = self.mock_supplier
        
        result = self.service.get_supplier(50)
        
        self.mock_supplier_repo.get_by_id.assert_called_once_with(50)
        self.assertEqual(result, self.mock_supplier)

    def test_list_all_suppliers(self):
        mock_list = [self.mock_supplier, MagicMock(spec=Supplier)]
        self.mock_supplier_repo.list_all.return_value = mock_list
        
        result = self.service.list_all_suppliers()
        
        self.mock_supplier_repo.list_all.assert_called_once()
        self.assertEqual(result, mock_list)

    def test_notify_reorder_for_low_stock(self):
        mock_product_low_stock = MagicMock(
            spec=Product, supplier_id=50, quantity_available=3
        )
        products_list = [mock_product_low_stock]
        
        self.mock_supplier_repo.get_by_id.return_value = self.mock_supplier

        self.service.notify_reorder(products_list)

        self.mock_supplier_repo.get_by_id.assert_called_once_with(50)
        self.mock_notification_service.notify_supplier_reorder.assert_called_once_with(
            mock_product_low_stock, self.mock_supplier
        )

    def test_notify_reorder_sufficient_stock(self):
        mock_product_high_stock = MagicMock(
            spec=Product, supplier_id=50, quantity_available=10
        )
        products_list = [mock_product_high_stock]
        
        self.mock_supplier_repo.get_by_id.return_value = self.mock_supplier

        self.service.notify_reorder(products_list)

        self.mock_supplier_repo.get_by_id.assert_called_once_with(50)
        self.mock_notification_service.notify_supplier_reorder.assert_not_called()

    def test_notify_reorder_unknown_supplier(self):
        mock_product_low_stock = MagicMock(
            spec=Product, supplier_id=99, quantity_available=2
        )
        products_list = [mock_product_low_stock]
        
        self.mock_supplier_repo.get_by_id.return_value = None

        self.service.notify_reorder(products_list)
        
        self.mock_supplier_repo.get_by_id.assert_called_once_with(99)
        self.mock_notification_service.notify_supplier_reorder.assert_not_called()

    def test_notify_reorder_mixed_list(self):
        mock_supplier_51 = MagicMock(spec=Supplier, supplier_id=51)
        
        prod_a = MagicMock(spec=Product, supplier_id=50, quantity_available=3)
        prod_b = MagicMock(spec=Product, supplier_id=50, quantity_available=10)
        prod_c = MagicMock(spec=Product, supplier_id=51, quantity_available=1)
        
        products_list = [prod_a, prod_b, prod_c]

        def get_supplier_side_effect(supplier_id):
            if supplier_id == 50:
                return self.mock_supplier
            if supplier_id == 51:
                return mock_supplier_51
            return None
        
        self.mock_supplier_repo.get_by_id.side_effect = get_supplier_side_effect
        self.service.notify_reorder(products_list)

        self.mock_supplier_repo.get_by_id.assert_has_calls([
            call(50), 
            call(50),
            call(51)  
        ])
        
        self.mock_notification_service.notify_supplier_reorder.assert_has_calls([
            call(prod_a, self.mock_supplier),
            call(prod_c, mock_supplier_51)
        ])
        self.assertEqual(self.mock_notification_service.notify_supplier_reorder.call_count, 2)


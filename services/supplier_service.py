from typing import List, Optional
from domain.models.product import Product
from domain.models.supplier import Supplier
from services.notification_service import NotificationService
from repositories.interfaces.supplier_repository import SupplierRepository


class SupplierService:
    def __init__(
        self,
        notification_service: NotificationService,
        supplier_repository: SupplierRepository,
    ) -> None:
        self._notification_service = notification_service
        self._repository = supplier_repository

    def register_supplier(self, supplier: Supplier) -> None:
        self._repository.add(supplier)  

    def notify_reorder(self, products: List[Product]) -> None:
        for product in products:
            supplier = self._repository.get_by_id(product.supplier_id)
            if supplier and product.quantity_available < 5:
                self._notification_service.notify_supplier_reorder(product, supplier)

    def get_supplier(self, supplier_id: int) -> Optional[Supplier]:
        return self._repository.get_by_id(supplier_id)

    def list_all_suppliers(self) -> List[Supplier]:
        return self._repository.list_all()

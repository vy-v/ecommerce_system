from typing import Dict, List, Optional
from domain.models.supplier import Supplier
from repositories.interfaces.supplier_repository import SupplierRepository

class InMemorySupplierRepository(SupplierRepository):
    def __init__(self) -> None:
        self._suppliers: Dict[int, Supplier] = {}
        self._next_id: int = 1

    def next_id(self) -> int:
        current = self._next_id
        self._next_id += 1
        return current

    def save(self, supplier: Supplier) -> None:
        self._suppliers[supplier.supplier_id] = supplier

    def get_by_id(self, supplier_id: int) -> Optional[Supplier]:
        return self._suppliers.get(supplier_id)

    def list_all(self) -> List[Supplier]:
        return list(self._suppliers.values())

    def add(self, supplier: Supplier) -> None:
        self.save(supplier)

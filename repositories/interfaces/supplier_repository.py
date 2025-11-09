from typing import Protocol, List, Optional
from domain.models.supplier import Supplier

class SupplierRepository(Protocol):
    def add(self, supplier: Supplier) -> None:
        ...
    
    def get_by_id(self, supplier_id: int) -> Optional[Supplier]:
        ...
    
    def list_all(self) -> List[Supplier]:
        ...

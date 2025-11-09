from typing import Protocol, List, Optional
from domain.models.product import Product

class ProductRepository(Protocol):
    def add(self, product: Product) -> None:
        ...
    
    def get_by_id(self, product_id: int) -> Optional[Product]:
        ...
    
    def list_all(self) -> List[Product]:
        ...

    def save(self, product: Product) -> None:  
        ...
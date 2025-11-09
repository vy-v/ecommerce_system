from typing import Dict, List, Optional
from domain.models.product import Product
from repositories.interfaces.product_repository import ProductRepository

class InMemoryProductRepository(ProductRepository):
    def __init__(self) -> None:
        self._products: Dict[int, Product] = {}
        self._next_id: int = 1

    def next_id(self) -> int:
        current = self._next_id
        self._next_id += 1
        return current

    def save(self, product: Product) -> None:
        self._products[product.product_id] = product

    def get_by_id(self, product_id: int) -> Optional[Product]:
        return self._products.get(product_id)

    def list_all(self) -> List[Product]:
        return list(self._products.values())

    def add(self, product: Product) -> None:
        self.save(product)

from typing import List, Optional
from domain.models.product import Product
from domain.value_objects.money import Money
from domain.value_objects.category import Category
from domain.value_objects.weight import Weight
from services.inventory_service import InventoryService
from services.supplier_service import SupplierService
from repositories.interfaces.product_repository import ProductRepository


class ProductService:
    def __init__(
        self,
        inventory_service: InventoryService,
        supplier_service: SupplierService,
        product_repo: ProductRepository,
    ):
        self._inventory_service = inventory_service
        self._supplier_service = supplier_service
        self._product_repo = product_repo

    def add_product(
        self,
        product_id: int,
        name: str,
        price: Money,
        quantity: int,
        category: Category,
        weight: Weight,
        supplier_id: int,
    ) -> Product:
        if self._product_repo.get_by_id(product_id):
            raise ValueError(f"Product with ID {product_id} already exists")

        self._inventory_service.add_product(
            product_id, name, price, quantity, category, weight, supplier_id
        )
        product = self._inventory_service.get_product(product_id)
        self._product_repo.save(product)
        return product

    def get_product(self, product_id: int) -> Optional[Product]:
        return self._product_repo.get_by_id(product_id)

    def get_products_by_category(self, category: Category) -> List[Product]:
        return [p for p in self._product_repo.list_all() if p.category == category]

    def update_product_price(self, product_id: int, new_price: Money) -> bool:
        product = self._product_repo.get_by_id(product_id)
        if not product:
            return False
        old_price = product.price.amount
        product.update_price(new_price)
        self._product_repo.save(product)
        print(f"Updated {product.name} price from ${old_price:.2f} to ${new_price.amount:.2f}")
        return True

    def get_low_stock_products(self, threshold: int = 10) -> List[Product]:
        return [p for p in self._product_repo.list_all() if p.quantity_available <= threshold]

    def restock_product(self, product_id: int, quantity: int, supplier_id: Optional[int] = None) -> bool:
        product = self._product_repo.get_by_id(product_id)
        if not product:
            print("Product not found")
            return False

        if supplier_id and product.supplier_id != supplier_id:
            print("Supplier mismatch")
            return False

        self._inventory_service.restock_product(product_id, quantity)
        self._product_repo.save(product)

        if product.quantity_available < 5:
            self._supplier_service.notify_reorder([product])

        print(f"Restocked {product.name} by {quantity}. New stock: {product.quantity_available}")
        return True

    def set_discount_eligible(self, product_id: int, eligible: bool) -> None:
        product = self._product_repo.get_by_id(product_id)
        if product:
            product.set_discount_eligible(eligible)  
            self._product_repo.save(product)

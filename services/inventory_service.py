from datetime import datetime
from typing import List, Dict
from domain.models.product import Product
from domain.value_objects.money import Money
from domain.value_objects.category import Category
from domain.value_objects.weight import Weight
from repositories.interfaces.product_repository import ProductRepository


class InventoryService:
    def __init__(self, product_repo: ProductRepository) -> None:
        self._product_repo = product_repo
        self._products: Dict[int, Product] = {} 
        self._inventory_logs: List[dict] = []

        for p in self._product_repo.list_all():
            self._products[p.product_id] = p

    def add_product(
        self,
        product_id: int,
        name: str,
        price: Money,
        quantity: int,
        category: Category,
        weight: Weight,
        supplier_id: int,
    ) -> None:
        if product_id in self._products:
            raise ValueError(f"Product ID {product_id} already exists.")

        product = Product(product_id, name, price, quantity, category, weight, supplier_id)
        self._products[product_id] = product
        self._product_repo.add(product)  
        self._log_inventory_change(product_id, quantity, "initial_stock")

    def get_product(self, product_id: int) -> Product:
        if product_id not in self._products:
            raise ValueError(f"Product ID {product_id} not found.")
        return self._products[product_id]

    def list_products(self) -> List[Product]:
        return list(self._products.values())

    def restock_product(self, product_id: int, quantity: int) -> None:
        product = self.get_product(product_id)
        product.restock(quantity)
        self._products[product_id] = product
        self._product_repo.add(product)
        self._log_inventory_change(product_id, quantity, "restock")

    def update_stock(self, product_id: int, quantity_change: int, reason: str) -> None:
        product = self.get_product(product_id)
        if quantity_change < 0:
            product.deduct_stock(-quantity_change)
        else:
            product.restock(quantity_change)

        self._products[product_id] = product
        self._product_repo.add(product)
        self._log_inventory_change(product_id, quantity_change, reason)

    def deduct_stock(self, product_id: int, quantity: int) -> None:
        product = self.get_product(product_id)
        product.deduct_stock(quantity)
        self._products[product_id] = product
        self._product_repo.add(product)
        self._log_inventory_change(product_id, -quantity, "deduct_stock")

    def update_price(self, product_id: int, new_price: Money) -> None:
        product = self.get_product(product_id)
        product.update_price(new_price)
        self._products[product_id] = product
        self._product_repo.add(product)
        self._log_inventory_change(product_id, 0, "price_update")

    def total_inventory_value(self) -> Money:
        if not self._products:
            return Money(0, "USD")
        total_amount = sum(p.price.amount * p.quantity_available for p in self._products.values())
        currency = next(iter(self._products.values())).price.currency
        return Money(total_amount, currency)

    def _log_inventory_change(self, product_id: int, quantity_change: int, reason: str) -> None:
        self._inventory_logs.append({
            "product_id": product_id,
            "quantity_change": quantity_change,
            "reason": reason,
            "timestamp": datetime.now(),
        })

    def get_inventory_logs(self) -> List[dict]:
        return list(self._inventory_logs)

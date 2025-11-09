from domain.value_objects.money import Money
from domain.value_objects.category import Category
from domain.value_objects.weight import Weight

class Product:
    def __init__(self, product_id: int, name: str, price: Money, quantity_available: int,
                 category: Category, weight: Weight, supplier_id: int) -> None:
        if not name.strip():
            raise ValueError("Product name cannot be empty.")
        if quantity_available < 0:
            raise ValueError("Quantity cannot be negative.")

        self.__product_id = product_id
        self.__name = name.strip()
        self.__price = price
        self.__quantity_available = quantity_available
        self.__category = category
        self.__weight = weight
        self.__supplier_id = supplier_id
        self.__discount_eligible = True

    @property
    def product_id(self) -> int:
        return self.__product_id

    @property
    def name(self) -> str:
        return self.__name

    @property
    def price(self) -> Money:
        return self.__price

    @property
    def quantity_available(self) -> int:
        return self.__quantity_available

    @property
    def category(self) -> Category:
        return self.__category

    @property
    def weight(self) -> Weight:
        return self.__weight

    @property
    def supplier_id(self) -> int:
        return self.__supplier_id

    @property
    def discount_eligible(self) -> bool:
        return self.__discount_eligible
    
    def set_discount_eligible(self, eligible: bool) -> None:
        self.__discount_eligible = eligible
    
    def has_stock(self, quantity: int) -> bool:
        if quantity <= 0:
            raise ValueError("Quantity to check must be positive.")
        return self.__quantity_available >= quantity

    def deduct_stock(self, quantity: int) -> None:
        if not self.has_stock(quantity):
            raise ValueError(f"Not enough stock for {self.name}.")
        self.__quantity_available -= quantity

    def restock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Quantity to restock must be positive.")
        self.__quantity_available += quantity

    def update_price(self, new_price: Money) -> None:
        if new_price.amount < 0:
            raise ValueError("Price cannot be negative.")
        self.__price = new_price
        
    def __repr__(self) -> str:
        return (
            f"Product(id={self.__product_id}, name='{self.__name}', "
            f"price={self.__price.amount} {self.__price.currency}, "
            f"qty={self.__quantity_available}, category={self.__category.name}, "
            f"supplier={self.__supplier_id})"
        )


from typing import Optional, Union
from decimal import Decimal
from domain.value_objects.money import Money
from domain.value_objects.discount import Discount


class OrderItem:
    def __init__(
        self,
        product_id: int,
        quantity: int,
        unit_price: Union[Money, float, Decimal],
        discount: Optional[Discount] = None
    ) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
        if not isinstance(unit_price, Money):
            unit_price = Money(unit_price)
        self.__product_id = product_id
        self.__quantity = quantity
        self.__unit_price = unit_price
        self.__discount = discount

    @property
    def product_id(self) -> int:
        return self.__product_id

    @property
    def item_id(self) -> int:
        return self.__product_id

    @property
    def quantity(self) -> int:
        return self.__quantity

    @property
    def unit_price(self) -> Money:
        return self.__unit_price

    @property
    def discount(self) -> Optional[Discount]:
        return self.__discount

    def subtotal(self) -> Money:
        return self.__unit_price * self.__quantity

    def apply_discount(self, discount: Discount) -> None:
        self.__discount = discount

    @property
    def total_price(self) -> Money:
        base_total = self.unit_price.amount * self.quantity
        if self.discount:
            discount_amount = base_total * (Decimal(self.discount.percentage) / Decimal("100"))
            final_total = base_total - discount_amount
        else:
            final_total = base_total
        return Money(final_total, self.unit_price.currency)

    def __repr__(self) -> str:
        discount_str = f"{self.__discount.percentage}%" if self.__discount else "None"
        return (
            f"OrderItem(product_id={self.product_id}, quantity={self.quantity}, "
            f"unit_price={self.unit_price.amount} {self.unit_price.currency}, "
            f"discount={discount_str}, total={self.total_price.amount} {self.unit_price.currency})"
        )

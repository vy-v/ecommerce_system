from decimal import Decimal
from domain.value_objects.money import Money


class Discount:
    def __init__(self, percentage: float) -> None:
        if not (0 <= percentage <= 100):
            raise ValueError("Discount percentage must be between 0 and 100.")
        self.__percentage = Decimal(str(percentage))

    @property
    def percentage(self) -> Decimal:
        return self.__percentage

    def calculate_amount(self, money: Money) -> Money:
        discount_value = money.amount * (self.__percentage / Decimal("100"))
        return Money(discount_value, money.currency)

    def apply(self, money: Money) -> Money:
        discount_money = self.calculate_amount(money)
        discounted_total = money.amount - discount_money.amount
        return Money(discounted_total, money.currency)
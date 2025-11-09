from decimal import Decimal, ROUND_HALF_UP
from typing import Union

class Money:
    def __init__(self, amount: Union[float, Decimal], currency: str = "USD") -> None:
        amount = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if amount < 0:
            raise ValueError("Money amount cannot be negative.")
        self.__amount = amount
        self.__currency = currency

    @property
    def amount(self) -> Decimal:
        return self.__amount

    @property
    def currency(self) -> str:
        return self.__currency

    def __sub__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Cannot subtract amounts with different currencies.")
        new_amount = self.amount - other.amount
        if new_amount < 0:
            new_amount = Decimal("0.00")
        return Money(new_amount, self.currency)

    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Cannot add amounts with different currencies.")
        return Money(self.amount + other.amount, self.currency)

    def __mul__(self, multiplier: float) -> "Money":
        return Money(self.amount * Decimal(str(multiplier)), self.currency)

    def __eq__(self, other: object) -> bool:
        """Checks for equality based on both amount and currency."""
        if not isinstance(other, Money):
            return NotImplemented
        return (self.amount == other.amount and 
                self.currency == other.currency)
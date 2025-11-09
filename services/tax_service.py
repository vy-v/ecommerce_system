from decimal import Decimal
from domain.value_objects.money import Money
from domain.models.customer import Customer


class TaxService:
    def __init__(self) -> None:
        self.__regional_rates = {
            "CA": Decimal("0.075"),
            "NY": Decimal("0.088"),
            "TX": Decimal("0.065"),
            "DEFAULT": Decimal("0.05"),
        }

    def calculate_tax(self, customer: Customer, amount: Money) -> Money:
        state = getattr(customer.address, "state", "DEFAULT")
        tax_rate = self.__regional_rates.get(state, self.__regional_rates["DEFAULT"])
        tax_amount = amount.amount * tax_rate

        return Money(tax_amount)

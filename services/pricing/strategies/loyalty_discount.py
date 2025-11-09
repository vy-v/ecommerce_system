from domain.value_objects.discount import Discount
from domain.value_objects.money import Money
from decimal import Decimal

class LoyaltyDiscount:
    def __init__(self, min_points: int = 100, max_percentage: float = 10.0, point_value: float = 0.01):
        self.__min_points = min_points
        self.__max_percentage = max_percentage
        self.__point_value = Decimal(str(point_value))  

    def apply_discount(self, base_total: Money, **context) -> Money:
        customer = context.get("customer")
        if not customer:
            return base_total

        loyalty_points = getattr(customer, "loyalty_points", 0)
        if loyalty_points < self.__min_points:
            return base_total

        max_discount_amount = Decimal(str(Discount(self.__max_percentage).calculate_amount(base_total).amount))
        points_discount_amount = Decimal(loyalty_points) * self.__point_value
        discount_amount = min(max_discount_amount, points_discount_amount)

        used_points = int(discount_amount / self.__point_value)
        customer.loyalty_points = max(0, loyalty_points - used_points)

        new_total = Decimal(base_total.amount) - discount_amount
        return Money(new_total, base_total.currency)

from domain.value_objects.discount import Discount
from domain.value_objects.money import Money

class BulkDiscount:
    def __init__(self) -> None:
        self.__tiers = {5: 2.0, 10: 5.0}  

    def apply_discount(self, base_total: Money, **context) -> Money:
        order_items = context.get("order_items", [])
        total_quantity = sum(item.quantity for item in order_items)
        applicable_discount = 0.0

        for threshold, percentage in sorted(self.__tiers.items()):
            if total_quantity >= threshold:
                applicable_discount = percentage

        if applicable_discount > 0:
            discount = Discount(applicable_discount)
            return discount.apply(base_total)
        return base_total


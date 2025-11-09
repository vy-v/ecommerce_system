from domain.value_objects.discount import Discount
from domain.value_objects.money import Money
from domain.enums.membership_tier import MembershipTier

class MembershipDiscount:
    def __init__(self) -> None:
        self.__tier_discounts = {
            MembershipTier.BRONZE: 3.0,
            MembershipTier.SILVER: 7.0,
            MembershipTier.GOLD: 15.0,
        }

    def apply_discount(self, base_total: Money, **context) -> Money:
        customer = context.get("customer")
        tier = getattr(customer, "membership_tier", MembershipTier.STANDARD)
        percentage = self.__tier_discounts.get(tier, 0)
        if percentage > 0:
            discount = Discount(percentage)
            return discount.apply(base_total)
        return base_total



from datetime import date
from domain.value_objects.discount import Discount
from domain.value_objects.promotion_code import PromotionCode
from domain.value_objects.category import Category
from domain.value_objects.money import Money


class Promotion:
    def __init__(
        self,
        promo_id: int,
        code: PromotionCode,
        discount: Discount,
        min_purchase: Money,
        valid_until: date,
        category: Category,
    ) -> None:
        self.__promo_id = promo_id
        self.__code = code
        self.__discount = discount
        self.__min_purchase = min_purchase
        self.__valid_until = valid_until
        self.__category = category
        self.__used_count = 0

    @property
    def promotion_id(self) -> int:
        return self.__promo_id

    @property
    def code(self) -> PromotionCode:
        return self.__code

    @property
    def discount(self) -> Discount:
        return self.__discount

    @property
    def valid_until(self) -> date:
        return self.__valid_until

    def is_valid(self, subtotal: Money, category: Category) -> bool:
        if date.today() > self.__valid_until:
            return False
        if subtotal.amount < self.__min_purchase.amount:
            return False
        if self.__category.name != "all" and self.__category != category:
            return False
        return True

    def apply(self, subtotal: Money) -> Money:
        return self.__discount.apply(subtotal)

    def increment_usage(self) -> None:
        self.__used_count += 1

    def __repr__(self) -> str:
        return (
            f"<Promotion id={self.promotion_id}, code={self.code.value}, "
            f"discount={self.discount.percentage}%, "
            f"category={self.__category.name}, used={self.__used_count}>"
        )

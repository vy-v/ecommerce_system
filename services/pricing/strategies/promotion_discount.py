import datetime
from typing import Dict, List, Optional
from domain.value_objects.money import Money
from domain.value_objects.promotion_code import PromotionCode
from domain.value_objects.category import Category
from domain.value_objects.discount import Discount
from domain.models.promotion import Promotion
from domain.models.order_item import OrderItem
from domain.models.product import Product


class PromotionDiscount:
    def __init__(self) -> None:
        self.__promotions: Dict[str, Promotion] = {}

    def add_promotion(
        self,
        code: str,
        percentage: int,
        min_purchase: float,
        expires_at: datetime.datetime,
        category_name: str,
    ) -> None:
        promo_id = len(self.__promotions) + 1
        promo_code = PromotionCode(code)
        discount = Discount(percentage)
        min_purchase_money = Money(min_purchase)
        valid_until = expires_at.date()  
        category = Category(category_name)

        promo = Promotion(
            promo_id,
            promo_code,
            discount,
            min_purchase_money,
            valid_until,
            category,
        )
        self.__promotions[code] = promo

    def remove_promotion(self, code: str) -> None:
        self.__promotions.pop(code, None)

    def apply_discount(
        self,
        base_total: Money,
        *,
        promotion_code: Optional[PromotionCode] = None,
        order_items: List[OrderItem],
        products: Dict[int, Product],
    ) -> Money:
        if not promotion_code:
            return base_total

        promo = self.__promotions.get(promotion_code.value)
        if not promo:
            return base_total

        applicable_category = None
        for item in order_items:
            product = products.get(item.product_id)
            if not product:
                continue
            if promo.is_valid(base_total, product.category):
                applicable_category = product.category
                break

        if not applicable_category:
            return base_total

        promo.increment_usage()
        return promo.apply(base_total)

    def list_promotions(self) -> List[Promotion]:
        return list(self.__promotions.values())

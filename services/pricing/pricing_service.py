from decimal import Decimal
from typing import List, Dict, Optional

from domain.value_objects.money import Money
from domain.value_objects.weight import Weight 
from domain.value_objects.promotion_code import PromotionCode
from domain.models.order_item import OrderItem
from domain.models.product import Product
from domain.models.customer import Customer
from domain.enums.shipping_method import ShippingMethod

from services.pricing.strategies.promotion_discount import PromotionDiscount
from services.pricing.strategies.bulk_discount import BulkDiscount
from services.pricing.strategies.loyalty_discount import LoyaltyDiscount
from services.pricing.strategies.membership_discount import MembershipDiscount
from services.tax_service import TaxService
from services.shipping_service import ShippingService


class PricingService:
    def __init__(
        self,
        promo_discount: PromotionDiscount,
        bulk_discount: BulkDiscount,
        loyalty_discount: LoyaltyDiscount,
        membership_discount: MembershipDiscount,
        tax_service: TaxService,
        shipping_service: ShippingService,
    ):
        self._promo_discount = promo_discount
        self._bulk_discount = bulk_discount
        self._loyalty_discount = loyalty_discount
        self._membership_discount = membership_discount
        self._tax_service = tax_service
        self._shipping_service = shipping_service

    def calculate_final_price(
        self,
        *,
        customer: Customer,
        order_items: List[OrderItem],
        products: Dict[int, Product],
        promotion_code: Optional[str] = None,
        shipping_method: ShippingMethod,
        base_total: Optional[Money] = None,
    ) -> Dict[str, Money]:

        if base_total is None:
            subtotal_amount = Decimal("0.00")
            for item in order_items:
                product = products[item.product_id]
                subtotal_amount += product.price.amount * item.quantity
            total = Money(subtotal_amount)
        else:
            total = base_total

        if promotion_code:
            promo_code_obj = PromotionCode(promotion_code)
            total = self._promo_discount.apply_discount(
                total,
                promotion_code=promo_code_obj,
                order_items=order_items,
                products=products,
            )

        total = self._bulk_discount.apply_discount(total, order_items=order_items, products=products)

        total = self._loyalty_discount.apply_discount(total, customer=customer)

        total = self._membership_discount.apply_discount(total, customer=customer)
        total_weight_kg = sum(
            (products[item.product_id].weight * item.quantity for item in order_items) # type: ignore[misc]
        )

        total_weight_obj = Weight(float(total_weight_kg))

        shipping_cost = self._shipping_service.calculate_cost(
            subtotal=total,
            total_weight=total_weight_obj, 
            method=shipping_method,
            customer=customer,
        )

        tax = self._tax_service.calculate_tax(customer, total)

        final_total = total + shipping_cost + tax

        return {
            "subtotal": total,
            "shipping_cost": shipping_cost,
            "tax": tax,
            "total_price": final_total,
        }
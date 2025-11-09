from decimal import Decimal
from typing import Dict
from datetime import datetime
import random

from domain.value_objects.money import Money
from domain.value_objects.weight import Weight
from domain.enums.shipping_method import ShippingMethod
from domain.enums.membership_tier import MembershipTier
from domain.models.order import Order
from domain.models.customer import Customer
from services.notification_service import NotificationService


class ShippingService:
    def __init__(self, notification_service: NotificationService) -> None:
        self._notification_service = notification_service

        self._rates = {
            ShippingMethod.EXPRESS: {"base": Decimal("25.00"), "per_kg": Decimal("0.50")},
            ShippingMethod.STANDARD: {"base": Decimal("10.00"), "per_kg": Decimal("0.30")},
            ShippingMethod.OVERNIGHT: {"base": Decimal("50.00"), "per_kg": Decimal("1.00")},
        }

        self._shipments: Dict[int, dict] = {}
        self._next_shipment_id = 1

    def calculate_cost(
        self,
        subtotal: Money,
        total_weight: Weight,
        method: ShippingMethod,
        customer: Customer,
    ) -> Money:
        rate = self._rates.get(method)
        if not rate:
            return Money(Decimal("0.00"), subtotal.currency)

        cost = rate["base"] + (Decimal(str(total_weight.kilograms)) * rate["per_kg"])
        shipping_cost = Money(cost, subtotal.currency)

        if method == ShippingMethod.EXPRESS and customer.membership_tier == MembershipTier.GOLD:
            shipping_cost = Money(cost * Decimal("0.5"), subtotal.currency)

        return shipping_cost

    def _generate_tracking_number(self, order_id: int) -> str:
        return f"TRACK{order_id}{random.randint(1000, 9999)}"

    def create_shipment(self, order: Order, customer: Customer) -> dict:
        if not order.tracking_number:
            order.ship(self._generate_tracking_number(order.order_id))

        shipment_id = self._next_shipment_id
        self._next_shipment_id += 1

        shipment = {
            "shipment_id": shipment_id,
            "order_id": order.order_id,
            "tracking_number": order.tracking_number.value if order.tracking_number else None,
            "created_at": datetime.now(),
            "status": "in_transit",
        }
        self._shipments[shipment_id] = shipment
        self._notification_service.send_order_status_update(
            customer,
            order.order_id,
            order.status.value  
        )
        return shipment
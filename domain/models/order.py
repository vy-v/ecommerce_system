from datetime import datetime
from typing import List, Optional

from domain.value_objects.tracking_number import TrackingNumber
from domain.value_objects.money import Money
from domain.enums.order_status import OrderStatus
from domain.enums.payment_type import PaymentType
from domain.models.order_item import OrderItem


class Order:
    def __init__(
        self,
        order_id: int,
        customer_id: int,
        items: List[OrderItem],
        status: OrderStatus,
        created_at: datetime,
        total_price: Money,
        shipping_cost: Money
    ) -> None:
        if not items:
            raise ValueError("Order must contain at least one item.")
        self.__order_id = order_id
        self.__customer_id = customer_id
        self.__items = items
        self.__status = status
        self.__created_at = created_at
        self.__total_price = total_price
        self.__shipping_cost = shipping_cost
        self.__tracking_number: Optional[TrackingNumber] = None
        self.__payment_method: Optional[PaymentType] = None

    @property
    def order_id(self) -> int:
        return self.__order_id

    @property
    def customer_id(self) -> int:
        return self.__customer_id

    @property
    def items(self) -> List[OrderItem]:
        return self.__items

    @property
    def status(self) -> OrderStatus:
        return self.__status

    @status.setter
    def status(self, new_status: OrderStatus) -> None:
        self.__status = new_status

    @property
    def created_at(self) -> datetime:
        return self.__created_at

    @property
    def total_price(self) -> Money:
        return self.__total_price

    @property
    def shipping_cost(self) -> Money:
        return self.__shipping_cost

    @property
    def tracking_number(self) -> Optional[TrackingNumber]:
        return self.__tracking_number

    @property
    def payment_method(self) -> Optional[PaymentType]:
        return self.__payment_method

    def subtotal(self) -> Money:
        total = Money(0, self.__total_price.currency)
        for item in self.__items:
            total += item.subtotal()
        return total

    def set_payment_details(self, payment_type: PaymentType) -> None:
        self.__payment_method = payment_type

    def ship(self, tracking_number_val: str) -> None:
        if self.status not in (OrderStatus.PENDING, OrderStatus.PAID):
            raise ValueError(f"Cannot ship an order with status {self.status.value}.")
        self.status = OrderStatus.SHIPPED
        self.__tracking_number = TrackingNumber(tracking_number_val)

    def cancel(self) -> None:
        if self.status in (OrderStatus.SHIPPED, OrderStatus.DELIVERED):
            raise ValueError(f"Cannot cancel an order that is already {self.status.value}.")
        self.status = OrderStatus.CANCELLED
        
    def apply_discount_amount(self, new_total: Money) -> None:
        self.__total_price = new_total

    def __repr__(self) -> str:
        return (
            f"Order(id={self.order_id}, customer_id={self.customer_id}, "
            f"status={self.status.name}, total={self.total_price.amount} {self.total_price.currency}, "
            f"shipping={self.shipping_cost.amount} {self.shipping_cost.currency}, "
            f"items={len(self.items)}, created_at={self.created_at.isoformat()})"
        )

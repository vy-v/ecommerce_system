from typing import List, Optional
from domain.models.order import Order

class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: List[Order] = []
        self._next_id: int = 1

    def add(self, order: Order) -> None:
        self._orders.append(order)

    def save(self, order: Order) -> None:
        for idx, o in enumerate(self._orders):
            if o.order_id == order.order_id:
                self._orders[idx] = order
                return
        self._orders.append(order)

    def get_by_id(self, order_id: int) -> Optional[Order]:
        for order in self._orders:
            if order.order_id == order_id:
                return order
        return None

    def list_all(self) -> List[Order]:
        return list(self._orders)

    def next_id(self) -> int:
        current_id = self._next_id
        self._next_id += 1
        return current_id

    def list_by_customer(self, customer_id: int) -> List[Order]:
        return [order for order in self._orders if order.customer_id == customer_id]

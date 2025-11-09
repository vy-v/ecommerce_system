from typing import Dict, List, Optional
from domain.models.order_item import OrderItem
from repositories.interfaces.order_item_repository import OrderItemRepository

class InMemoryOrderItemRepository(OrderItemRepository):
    def __init__(self) -> None:
        self.items: Dict[int, OrderItem] = {}

    def add(self, item: OrderItem) -> None:
        self.items[item.item_id] = item

    def get_by_id(self, item_id: int) -> Optional[OrderItem]:
        return self.items.get(item_id)

    def list_all(self) -> List[OrderItem]:
        return list(self.items.values())

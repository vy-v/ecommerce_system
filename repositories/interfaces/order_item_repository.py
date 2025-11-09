from typing import Protocol, List, Optional
from domain.models.order_item import OrderItem

class OrderItemRepository(Protocol):
    def add(self, item: OrderItem) -> None:
        ...
    
    def get_by_id(self, item_id: int) -> Optional[OrderItem]:
        ...
    
    def list_all(self) -> List[OrderItem]:
        ...
        

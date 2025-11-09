from typing import Protocol, List, Optional
from domain.models.order import Order

class OrderRepository(Protocol):
    def add(self, order: Order) -> None:
        ...
    
    def get_by_id(self, order_id: int) -> Optional[Order]:
        ...
    
    def list_all(self) -> List[Order]:
        ...
        
    def list_by_customer(self, customer_id: int) -> List[Order]:
        ...

    def next_id(self) -> int:
        ...

    def save(self, order: Order) -> None:
        ...

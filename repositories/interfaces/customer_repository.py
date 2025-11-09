from typing import Protocol, List, Optional
from domain.models.customer import Customer

class CustomerRepository(Protocol):
    def add(self, customer: Customer) -> None:
        ...
    
    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        ...
    
    def list_all(self) -> List[Customer]:
        ...

    def save(self, customer: Customer) -> None: 
        ...
        
    def add_loyalty_points(self, customer_id: int, points: int) -> None:
        ...
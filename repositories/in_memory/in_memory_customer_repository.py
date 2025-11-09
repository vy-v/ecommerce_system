from typing import Dict, List, Optional
from domain.models.customer import Customer
from repositories.interfaces.customer_repository import CustomerRepository

class InMemoryCustomerRepository(CustomerRepository):
    def __init__(self) -> None:
        self._customers: Dict[int, Customer] = {}
        self._next_id: int = 1

    def next_id(self) -> int:
        current = self._next_id
        self._next_id += 1
        return current

    def save(self, customer: Customer) -> None:
        self._customers[customer.customer_id] = customer

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self._customers.get(customer_id)

    def list_all(self) -> List[Customer]:
        return list(self._customers.values())

    def add_customer(self, customer: Customer) -> None:
        self.save(customer)

    def add_loyalty_points(self, customer_id: int, points: int) -> None:
        customer = self.get_by_id(customer_id)
        if customer is not None:
            customer.add_loyalty_points(points)
            self.save(customer)
        else:
            raise ValueError(f"Customer ID {customer_id} not found")

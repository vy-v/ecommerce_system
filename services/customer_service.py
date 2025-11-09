from typing import Optional, List, Tuple

from domain.models.customer import Customer
from domain.value_objects.phone_number import PhoneNumber
from domain.value_objects.address import Address
from domain.value_objects.email import Email
from domain.value_objects.loyalty_points import LoyaltyPoints
from domain.enums.membership_tier import MembershipTier
from services.notification_service import NotificationService
from repositories.interfaces.customer_repository import CustomerRepository


class CustomerService:
    def __init__(
        self,
        customer_repo: CustomerRepository,
        notification_service: NotificationService,
        reporting_service=None,
    ) -> None:
        self._customer_repo = customer_repo
        self._notification_service = notification_service
        self._reporting_service = reporting_service

    def set_reporting_service(self, reporting_service) -> None:
        self._reporting_service = reporting_service

    def add_customer(
        self,
        customer_id: int,
        name: str,
        email: Email,
        membership_tier: MembershipTier,
        phone: Optional[str] = None,
        addr: Optional[str] = None,
    ) -> Customer:
        if self._customer_repo.get_by_id(customer_id):
            raise ValueError(f"Customer with ID {customer_id} already exists")

        phone_vo = PhoneNumber(phone) if phone else PhoneNumber("0000000")
        addr_vo: Address
        if addr:
            try:
                street, city_zip = addr.split(",", 1)
                city, zip_code = city_zip.strip().rsplit(" ", 1)
                addr_vo = Address(street.strip(), city.strip(), zip_code.strip())
            except Exception as e:
                raise ValueError(f"Invalid address format: {addr}") from e
        else:
            addr_vo = Address("Unknown Street", "Unknown City", "00000")

        customer = Customer(
            customer_id=customer_id,
            name=name,
            email=email,
            membership_tier=membership_tier,
            phone=phone_vo,
            address=addr_vo,
            loyalty_points=LoyaltyPoints(0),
        )

        self._customer_repo.save(customer)
        return customer

    def get_customer(self, customer_id: int) -> Optional[Customer]:
        return self._customer_repo.get_by_id(customer_id)

    def add_loyalty_points(self, customer_id: int, points: int) -> None:
        customer = self.get_customer(customer_id)
        if not customer:
            return
        customer.add_loyalty_points(points)
        self._customer_repo.save(customer)

    def redeem_loyalty_points(self, customer_id: int, points: int) -> None:
        customer = self.get_customer(customer_id)
        if not customer:
            return
        customer.redeem_loyalty_points(points)
        self._customer_repo.save(customer)

    def upgrade_membership(self, customer_id: int) -> bool:
        if not self._reporting_service:
            raise RuntimeError("ReportingService is not injected into CustomerService")

        customer = self.get_customer(customer_id)
        if not customer:
            return False

        lifetime_value = self._reporting_service.get_customer_lifetime_value(customer_id)

        updated = False
        if lifetime_value >= 1000 and customer.membership_tier != MembershipTier.GOLD:
            customer.update_membership(MembershipTier.GOLD)
            updated = True
        elif lifetime_value >= 500 and customer.membership_tier == MembershipTier.STANDARD:
            customer.update_membership(MembershipTier.SILVER)
            updated = True
        elif lifetime_value >= 200 and customer.membership_tier == MembershipTier.STANDARD:
            customer.update_membership(MembershipTier.BRONZE)
            updated = True

        if updated:
            self._customer_repo.save(customer)
        return updated

    def get_top_customers(self, limit: int = 10) -> List[Tuple[int, float]]:
        if not self._reporting_service:
            raise RuntimeError("ReportingService is not injected into CustomerService")

        customer_spending = {
            customer.customer_id: self._reporting_service.get_customer_lifetime_value(customer.customer_id)
            for customer in self._customer_repo.list_all()
        }
        sorted_customers = sorted(customer_spending.items(), key=lambda x: x[1], reverse=True)
        return sorted_customers[:limit]

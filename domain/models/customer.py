from typing import List
from domain.value_objects.email import Email
from domain.value_objects.phone_number import PhoneNumber
from domain.value_objects.address import Address
from domain.value_objects.loyalty_points import LoyaltyPoints
from domain.enums.membership_tier import MembershipTier

class Customer:
    def __init__(
        self,
        customer_id: int,
        name: str,
        email: Email,
        membership_tier: MembershipTier,
        phone: PhoneNumber,
        address: Address,
        loyalty_points: LoyaltyPoints,
    ) -> None:
        if not name.strip():
            raise ValueError("Customer name cannot be empty.")
        self.__customer_id = customer_id
        self.__name = name.strip()
        self.__email = email
        self.__membership_tier = membership_tier
        self.__phone = phone
        self.__address = address
        self.__loyalty_points = loyalty_points
        self.__order_history: List[int] = []

    @property
    def customer_id(self) -> int:
        return self.__customer_id

    @property
    def name(self) -> str:
        return self.__name

    @property
    def email(self) -> Email:
        return self.__email

    @property
    def membership_tier(self) -> MembershipTier:
        return self.__membership_tier

    @property
    def phone(self) -> PhoneNumber:
        return self.__phone

    @property
    def address(self) -> Address:
        return self.__address

    @property
    def loyalty_points(self) -> LoyaltyPoints:
        return self.__loyalty_points

    @property
    def order_history(self) -> List[int]:
        return list(self.__order_history)

    def add_order(self, order_id: int) -> None:
        self.__order_history.append(order_id)

    def add_loyalty_points(self, points_to_add: int) -> None:
        if points_to_add < 0:
            raise ValueError("Cannot add negative loyalty points.")
        self.__loyalty_points = self.__loyalty_points + points_to_add

    def redeem_loyalty_points(self, points_to_redeem: int) -> None:
        if points_to_redeem < 0:
            raise ValueError("Cannot redeem negative points.")
        if self.__loyalty_points < points_to_redeem:
            raise ValueError("Not enough loyalty points.")
        self.__loyalty_points = self.__loyalty_points - points_to_redeem

    def update_membership(self, new_tier: MembershipTier) -> None:
        self.__membership_tier = new_tier

    def __repr__(self) -> str:
        return (
            f"Customer("
            f"id={self.__customer_id}, "
            f"name='{self.__name}', "
            f"email='{self.__email}', "
            f"tier={self.__membership_tier.name}, "
            f"points={self.__loyalty_points.points})"
        )

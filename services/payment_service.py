from typing import Dict, Any
from domain.value_objects.money import Money
from domain.enums.payment_type import PaymentType


class PaymentService:
    def validate_payment(self, payment_info: Dict[str, Any], total: Money) -> bool:
        if not payment_info.get("valid"):
            print("Payment failed - invalid payment info")
            return False

        payment_type = payment_info.get("type")
        if payment_type == PaymentType.CREDIT_CARD.value:
            card_number = payment_info.get("card_number", "")
            if len(card_number) < 16:
                print("Invalid card number")
                return False
        elif payment_type == PaymentType.PAYPAL.value:
            if not payment_info.get("email"):
                print("PayPal email required")
                return False

        amount = Money(payment_info.get("amount", 0))
        if amount.amount < total.amount:
            print("Insufficient payment amount")
            return False

        return True

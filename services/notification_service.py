
import datetime
from typing import Optional, Dict
from domain.models.customer import Customer
from domain.models.order import Order
from domain.models.product import Product
from domain.models.supplier import Supplier
from domain.enums.membership_tier import MembershipTier
from domain.enums.customer_segment import CustomerSegment

class NotificationService:
    def __init__(self) -> None:
        pass

    def send_order_confirmation(self, customer: Customer, order_id: int, total: float) -> None:
        print(f"To: {customer.email}: Order {order_id} confirmed! Total: ${total:.2f}")
        if customer.phone:
            print(f"SMS to {customer.phone.number}: Order {order_id} confirmed")

    def notify_supplier_reorder(self, product: Product, supplier: Supplier) -> None:
        print(f"Email to {supplier.email}: Low stock alert for {product.name}")

    def send_order_cancellation_notice(self, customer: Customer, order_id: int, reason: str) -> None:
        print(f"To: {customer.email}: Order {order_id} has been cancelled. Reason: {reason}")
        
    def send_order_status_update(self, customer: Customer, order_id: int, new_status: str) -> None:
        print(f"To: {customer.email}: Order {order_id} status changed to {new_status}")

    def send_marketing_email(
        self,
        customers: list[Customer],
        customer_segment: CustomerSegment,
        message: str,
        orders: Optional[Dict[int, Order]] = None
    ) -> None:
        count = 0
        for customer in customers:
            send = False

            if customer_segment == CustomerSegment.ALL:
                send = True
            elif customer_segment == CustomerSegment.GOLD and customer.membership_tier == MembershipTier.GOLD:
                send = True
            elif customer_segment == CustomerSegment.INACTIVE:
                has_recent_order = False
                cutoff = datetime.datetime.now() - datetime.timedelta(days=90)

                if orders:
                    for order_id in customer.order_history:
                        order = orders.get(order_id)
                        if order and order.created_at > cutoff:
                            has_recent_order = True
                            break

                if not has_recent_order:
                    send = True

            if send:
                print(f"Email to {customer.email}: {message}")
                count += 1

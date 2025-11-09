from datetime import datetime
from typing import List, Optional, Dict

from domain.models.order import Order
from domain.models.order_item import OrderItem
from domain.models.product import Product
from domain.value_objects.money import Money
from domain.enums.shipping_method import ShippingMethod
from domain.enums.payment_type import PaymentType
from domain.enums.order_status import OrderStatus
from domain.value_objects.discount import Discount

from services.pricing.pricing_service import PricingService
from services.notification_service import NotificationService
from services.shipping_service import ShippingService
from services.inventory_service import InventoryService
from repositories.interfaces.order_repository import OrderRepository
from repositories.interfaces.customer_repository import CustomerRepository


class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        customer_repo: CustomerRepository,
        products: Dict[int, Product],
        pricing_service: PricingService,
        notification_service: NotificationService,
        inventory_service: InventoryService,
        shipping_service: ShippingService, 
    ):
        self._order_repo = order_repo
        self._customer_repo = customer_repo
        self._products = products
        self._pricing_service = pricing_service
        self._notification_service = notification_service
        self._inventory_service = inventory_service
        self._shipping_service = shipping_service

    def get_order(self, order_id: int) -> Optional[Order]:
        return self._order_repo.get_by_id(order_id)

    def get_orders_by_customer(self, customer_id: int) -> List[Order]:
        return self._order_repo.list_by_customer(customer_id)

    def get_all_orders(self) -> List[Order]:
        return self._order_repo.list_all()

    def create_order(
        self,
        customer_id: int,
        order_items: List[OrderItem],
        payment_type: PaymentType,
        shipping_method: ShippingMethod,
        promotion_code: Optional[str] = None,
    ) -> Optional[Order]:

        customer = self._customer_repo.get_by_id(customer_id)
        if not customer:
            print(f"Customer {customer_id} not found.")
            return None

        for item in order_items:
            inventory_item = self._inventory_service.get_product(item.product_id)
            if not inventory_item or inventory_item.quantity_available < item.quantity:
                product = self._products.get(item.product_id)
                print(f"Not enough stock for {product.name if product else item.product_id}")
                return None

        pricing_components = self._pricing_service.calculate_final_price(
            order_items=order_items,
            customer=customer,
            products=self._products,
            shipping_method=shipping_method,
            promotion_code=promotion_code,
        )
        total_price: Money = pricing_components["total_price"]
        shipping_cost: Money = pricing_components["shipping_cost"]

        for item in order_items:
            self._inventory_service.update_stock(item.product_id, -item.quantity, "order_placed")

        order = Order(
            order_id=self._order_repo.next_id(),
            customer_id=customer_id,
            items=order_items,
            status=OrderStatus.PENDING,
            created_at=datetime.now(),
            total_price=total_price, 
            shipping_cost=shipping_cost,
        )
        order.set_payment_details(payment_type)
        self._order_repo.save(order)

        self._customer_repo.add_loyalty_points(customer_id, int(pricing_components["subtotal"].amount))
        self._notification_service.send_order_confirmation(customer, order.order_id, float(total_price.amount))

        return order

    def ship_order(self, order_id: int) -> Optional[dict]:
        order = self._order_repo.get_by_id(order_id)
        if not order:
            print(f"Order {order_id} not found.")
            return None

        customer = self._customer_repo.get_by_id(order.customer_id)
        if not customer:
            print(f"Customer not found for order {order_id}")
            return None

        shipment = self._shipping_service.create_shipment(order, customer)
        order.status = OrderStatus.SHIPPED
        self._order_repo.save(order)
        tracking = order.tracking_number.value if order.tracking_number else "N/A"
        print(f"Order {order_id} shipped successfully. Tracking: {tracking}")
        return shipment

    def cancel_order(self, order_id: int, reason: str) -> bool:
        order = self._order_repo.get_by_id(order_id)
        if not order:
            print(f"Order {order_id} not found.")
            return False

        if order.status in (OrderStatus.SHIPPED, OrderStatus.DELIVERED):
            print(f"Cannot cancel order {order_id} with status {order.status.value}.")
            return False

        for item in order.items:
            self._inventory_service.update_stock(item.product_id, item.quantity, "order_canceled")

        order.cancel()
        self._order_repo.save(order)

        customer = self._customer_repo.get_by_id(order.customer_id)
        if customer:
            self._notification_service.send_order_cancellation_notice(customer, order_id, reason)

        print(f"Order {order_id} canceled: {reason}")
        return True

    def apply_discount_to_order(self, order_id: int, discount: Discount) -> Optional[Order]:
        order = self._order_repo.get_by_id(order_id)
        if not order:
            print(f"Order {order_id} not found.")
            return None
        try:
            new_total = discount.apply(order.total_price)
            order.apply_discount_amount(new_total)  
            self._order_repo.save(order)
            print(f"Discount applied to order {order_id}. New total: ${new_total.amount:.2f}")
        except ValueError as e:
            print(e)
            return None
        return order

    def update_order_status(self, order_id: int, new_status: str) -> Optional[Order]:
        order = self._order_repo.get_by_id(order_id)
        if not order:
            print(f"Order {order_id} not found.")
            return None

        try:
            status_enum = OrderStatus[new_status.upper()]
        except KeyError:
            print(f"Invalid order status: {new_status}")
            return None

        if status_enum == OrderStatus.SHIPPED:
            customer = self._customer_repo.get_by_id(order.customer_id)
            if not customer:
                print(f"Customer {order.customer_id} not found.")
                return order

            self._shipping_service.create_shipment(order, customer)
            order.status = OrderStatus.SHIPPED
            tracking = order.tracking_number.value if order.tracking_number else "N/A"
            print(f"Order {order.order_id} shipped. Tracking: {tracking}")
        else:
            order.status = status_enum
            print(f"Order {order.order_id} status updated to {status_enum.value}")

        self._order_repo.save(order)
        return order

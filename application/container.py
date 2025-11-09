from services.customer_service import CustomerService
from services.order_service import OrderService
from services.product_service import ProductService
from services.inventory_service import InventoryService
from services.supplier_service import SupplierService
from services.pricing.pricing_service import PricingService
from services.shipping_service import ShippingService
from services.tax_service import TaxService
from services.notification_service import NotificationService
from services.reporting_service import ReportingService

from services.pricing.strategies.promotion_discount import PromotionDiscount
from services.pricing.strategies.bulk_discount import BulkDiscount
from services.pricing.strategies.loyalty_discount import LoyaltyDiscount
from services.pricing.strategies.membership_discount import MembershipDiscount

from repositories.in_memory.in_memory_customer_repository import InMemoryCustomerRepository
from repositories.in_memory.in_memory_supplier_repository import InMemorySupplierRepository
from repositories.in_memory.in_memory_product_repository import InMemoryProductRepository
from repositories.in_memory.in_memory_order_repository import InMemoryOrderRepository


def create_application():
    customer_repo = InMemoryCustomerRepository()
    supplier_repo = InMemorySupplierRepository()
    product_repo = InMemoryProductRepository()
    order_repo = InMemoryOrderRepository()

    notification_service = NotificationService()
    inventory_service = InventoryService(product_repo)
    supplier_service = SupplierService(notification_service, supplier_repo)
    shipping_service = ShippingService(notification_service)
    tax_service = TaxService()

    promo_discount = PromotionDiscount()
    bulk_discount = BulkDiscount()
    loyalty_discount = LoyaltyDiscount()
    membership_discount = MembershipDiscount()

    pricing_service = PricingService(
        promo_discount,
        bulk_discount,
        loyalty_discount,
        membership_discount,
        tax_service,
        shipping_service,
    )

    customer_service = CustomerService(customer_repo, notification_service)
    product_service = ProductService(inventory_service, supplier_service, product_repo)

    order_service = OrderService(
        order_repo=order_repo,
        customer_repo=customer_repo,
        products={p.product_id: p for p in product_repo.list_all()},
        pricing_service=pricing_service,
        notification_service=notification_service,
        inventory_service=inventory_service,
        shipping_service=shipping_service,
    )

    reporting_service = ReportingService(
        customer_service=customer_service,
        order_service=order_service,
        products={p.product_id: p for p in product_repo.list_all()},
    )

    customer_service.set_reporting_service(reporting_service)

    return {
        "customer_service": customer_service,
        "order_service": order_service,
        "product_service": product_service,
        "inventory_service": inventory_service,
        "supplier_service": supplier_service,
        "pricing_service": pricing_service,
        "shipping_service": shipping_service,
        "tax_service": tax_service,
        "promo_discount": promo_discount,
        "bulk_discount": bulk_discount,
        "loyalty_discount": loyalty_discount,
        "membership_discount": membership_discount,
        "notification_service": notification_service,
        "reporting_service": reporting_service,
    }

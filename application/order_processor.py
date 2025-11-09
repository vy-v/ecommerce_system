from datetime import datetime, timedelta
from typing import Optional
from domain.value_objects.email import Email
from domain.value_objects.money import Money
from application.container import create_application
from domain.models.order_item import OrderItem
from domain.models.customer import Customer
from domain.enums.shipping_method import ShippingMethod
from domain.models.supplier import Supplier
from services.pricing.strategies.promotion_discount import PromotionDiscount


def run_demo() -> None:
    app = create_application()

    customer_service = app["customer_service"]
    product_service = app["product_service"]
    inventory_service = app["inventory_service"]
    supplier_service = app["supplier_service"]
    pricing_service = app["pricing_service"]
    reporting_service = app["reporting_service"]
    order_service = app["order_service"]

    print("=" * 60)
    print("E-Commerce System Demo")
    print("=" * 60)

    print("\n1. Setting up suppliers...")
    suppliers = [
        (1, "TechDistributor Inc", "orders@techdist.com", 4.5),
        (2, "ElectroSupply Co", "sales@electro.com", 4.2),
        (3, "GadgetWholesale", "info@gadgetwholesale.com", 4.8),
    ]
    for sid, name, email_str, score in suppliers:
        supplier = Supplier(
            supplier_id=sid,
            name=name,
            email=Email(email_str),
            reliability_score=score,
        )
        supplier_service.register_supplier(supplier)

    print("\n2. Adding products to inventory...")
    products = [
        (1, "Laptop Pro 15", Money(999.99), 15, "Electronics", 2.5, 1),
        (2, "Wireless Mouse", Money(29.99), 50, "Electronics", 0.2, 2),
        (3, "Mechanical Keyboard", Money(79.99), 30, "Electronics", 1.0, 2),
        (4, "4K Monitor", Money(299.99), 20, "Electronics", 5.0, 1),
        (5, "USB-C Hub", Money(49.99), 40, "Electronics", 0.3, 3),
        (6, "Laptop Bag", Money(39.99), 25, "Accessories", 0.8, 3),
        (7, "Desk Lamp", Money(34.99), 35, "Accessories", 1.2, 3),
        (8, "Ergonomic Chair", Money(299.99), 10, "Furniture", 15.0, 1),
        (9, "Standing Desk", Money(499.99), 8, "Furniture", 25.0, 1),
        (10, "Webcam HD", Money(79.99), 45, "Electronics", 0.4, 2),
    ]
    for pid, name, price, qty, cat, weight, sid in products:
        product_service.add_product(pid, name, price, qty, cat, weight, sid)
    
    product_dict = {p.product_id: p for p in product_service._product_repo.list_all()}

    order_service._products = product_dict
    reporting_service._products = product_dict


    print("\n3. Creating customer accounts...")
    customers = [
        (101, "Alice Smith", "alice@email.com", "gold", "555-0101", "123 Main St, CA 94102"),
        (102, "Bob Jones", "bob@email.com", "silver", "555-0102", "456 Oak Ave, NY 10001"),
        (103, "Charlie Brown", "charlie@email.com", "standard", "555-0103", "789 Pine Rd, TX 75001"),
        (104, "Diana Prince", "diana@email.com", "bronze", "555-0104", "321 Elm St, CA 90210"),
        (105, "Eve Wilson", "eve@email.com", "standard", "555-0105", "654 Maple Dr, NY 10002"),
    ]
    for cid, name, email, tier, phone, addr in customers:
        customer_service.add_customer(cid, name, email, tier, phone, addr)

    order_service._products = {p.product_id: p for p in product_service._product_repo.list_all()}
    order_service._customers = {c.customer_id: c for c in customer_service._customer_repo.list_all()}

    print("\n4. Setting up promotions...")
    promo_discount: PromotionDiscount = pricing_service._promo_discount
    promo_discount.add_promotion("SAVE15", 15, 100, datetime.now() + timedelta(days=30), "Electronics")
    promo_discount.add_promotion("WELCOME10", 10, 0, datetime.now() + timedelta(days=60), "all")
    promo_discount.list_promotions()

    orders_to_process = [
        {
            "label": "first order",
            "customer_id": 101,
            "items": [
                OrderItem(1, 1, Money(999.99)),
                OrderItem(2, 2, Money(29.99)),
                OrderItem(5, 1, Money(49.99)),
            ],
            "payment": {"valid": True, "type": "credit_card", "card_number": "1234567890123456", "amount": Money(1000)},
            "promo": "SAVE15",
            "shipping": ShippingMethod.EXPRESS,
        },
        {
            "label": "second order",
            "customer_id": 103,
            "items": [
                OrderItem(3, 5, Money(79.99)),
                OrderItem(10, 3, Money(79.99)),
            ],
            "payment": {"valid": True, "type": "paypal", "email": "charlie@email.com", "amount": Money(700)},
            "promo": None,
            "shipping": ShippingMethod.STANDARD,
        },
        {
            "label": "third order",
            "customer_id": 104,
            "items": [
                OrderItem(8, 1, Money(299.99)),
                OrderItem(7, 2, Money(34.99)),
            ],
            "payment": {"valid": True, "type": "credit_card", "card_number": "9876543210987654", "amount": Money(400)},
            "promo": None,
            "shipping": ShippingMethod.STANDARD,
        },
    ]

    for idx, o in enumerate(orders_to_process, start=5):
        print(f"\n{idx}. Processing {o['label']}...")
        order = order_service.create_order(
            o["customer_id"],
            o["items"],
            o["payment"],
            promotion_code=o["promo"],
            shipping_method=o["shipping"],
        )
        if order:
            print(f"Order {order.order_id} created successfully!")
            print(f"  Total: ${order.total_price.amount:.2f} (includes ${order.shipping_cost.amount:.2f} shipping)")
            print(f"  Status: {order.status.value}")

            print("\n-> 8.Shipping an order...")
            order_service.update_order_status(order.order_id, "shipped")

    print("\n9. Checking inventory status...")
    low_stock = [p for p in inventory_service.list_products() if p.quantity_available < 15]
    if low_stock:
        print(f"Found {len(low_stock)} low-stock products:")
        for p in low_stock[:3]:
            print(f"  - {p.name}: {p.quantity_available} units")

    print("\n10. Generating sales report...")
    start = datetime.now() - timedelta(days=1)
    end = datetime.now() + timedelta(days=1)
    report = reporting_service.generate_sales_report(start, end)

    print(f"Total Sales: ${report['total_sales']:.2f}")
    print(f"Total Orders: {report['total_orders']}")
    for cat, rev in report["revenue_by_category"].items():
        print(f"  {cat}: ${rev:.2f}")

    print("\n11. Customer lifetime values...")
    def get_customer(customer_id: int) -> Optional[Customer]:
        return customer_service._customer_repo.get_by_id(customer_id)

    def get_customer_lifetime_value(customer_id: int) -> float:
        orders = order_service.get_orders_by_customer(customer_id)
        total_value = sum(float(o.total_price.amount) for o in orders)
        return total_value

    for cust_id in [101, 102, 103, 104]:
        customer = get_customer(cust_id)
        if customer:
            ltv = get_customer_lifetime_value(cust_id)
            print(f"{customer.name} ({customer.membership_tier}): ${ltv:.2f}")
        else:
            print(f"Customer {cust_id} not found.")

    print("\n" + "=" * 60)
    print("Demo completed!")
    print("=" * 60)

if __name__ == "__main__":
    run_demo()
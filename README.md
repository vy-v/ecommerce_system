# Refactored Architecture: 

```
.
├── Project.pdf
├── README.md
├── application
│   ├── __init__.py
│   ├── container.py
│   └── order_processor.py
├── config
│   ├── mypy.ini
│   └── pyproject.toml
├── domain
│   ├── __init__.py
│   ├── enums
│   │   ├── customer_segment.py
│   │   ├── membership_tier.py
│   │   ├── order_status.py
│   │   ├── payment_type.py
│   │   └── shipping_method.py
│   ├── models
│   │   ├── customer.py
│   │   ├── order.py
│   │   ├── order_item.py
│   │   ├── product.py
│   │   ├── promotion.py
│   │   └── supplier.py
│   └── value_objects
│       ├── __init__.py
│       ├── address.py
│       ├── category.py
│       ├── discount.py
│       ├── email.py
│       ├── loyalty_points.py
│       ├── money.py
│       ├── phone_number.py
│       ├── promotion_code.py
│       ├── tax_rate.py
│       ├── tracking_number.py
│       └── weight.py
├── repositories
│   ├── __init__.py
│   ├── in_memory
│   │   ├── __init__.py
│   │   ├── in_memory_customer_repository.py
│   │   ├── in_memory_order_item_repository.py
│   │   ├── in_memory_order_repository.py
│   │   ├── in_memory_product_repository.py
│   │   ├── in_memory_promotion_repository.py
│   │   └── in_memory_supplier_repository.py
│   └── interfaces
│       ├── customer_repository.py
│       ├── order_item_repository.py
│       ├── order_repository.py
│       ├── product_repository.py
│       ├── promotion_repository.py
│       └── supplier_repository.py
├── services
│   ├── __init__.py
│   ├── customer_service.py
│   ├── inventory_service.py
│   ├── notification_service.py
│   ├── order_service.py
│   ├── payment_service.py
│   ├── pricing
│   │   ├── __init__.py
│   │   ├── pricing_service.py
│   │   └── strategies
│   │       ├── __init__.py
│   │       ├── bulk_discount.py
│   │       ├── loyalty_discount.py
│   │       ├── membership_discount.py
│   │       └── promotion_discount.py
│   ├── product_service.py
│   ├── reporting_service.py
│   ├── shipping_service.py
│   ├── supplier_service.py
│   └── tax_service.py
└── tests
    ├── __init__.py
    ├── test_domain
    │   ├── __init__.py
    │   ├── test_models
    │   │   ├── __init__.py
    │   │   ├── test_customer.py
    │   │   ├── test_order.py
    │   │   ├── test_order_item.py
    │   │   ├── test_product.py
    │   │   ├── test_promotion.py
    │   │   └── test_supplier.py
    │   └── test_value_objects
    │       ├── __init__.py
    │       ├── test_address.py
    │       ├── test_category.py
    │       ├── test_discount.py
    │       ├── test_email.py
    │       ├── test_loyalty_points.py
    │       ├── test_money.py
    │       ├── test_phone_number.py
    │       ├── test_promotion.py
    │       ├── test_tax_rate.py
    │       ├── test_tracking_number.py
    │       └── test_weight.py
    ├── test_integration
    │   └── __init__.py
    └── test_services
        ├── __init__.py
        ├── test_customer_service.py
        ├── test_inventory_service.py
        ├── test_notification_service.py
        ├── test_order_service.py
        ├── test_payment_service.py
        ├── test_pricing
        │   ├── __init__.py
        │   ├── test_pricing_service.py
        │   └── test_strategies
        │       ├── __init__.py
        │       ├── test_bulk_discount.py
        │       ├── test_loyalty_discount.py
        │       ├── test_membership_discount.py
        │       └── test_promotion_discount.py
        ├── test_product_service.py
        ├── test_reporting_service.py
        ├── test_shipping_service.py
        ├── test_supplier_service.py
        └── test_tax_service.py

```
# Required:
Python 3.9.21

# Running the application:
'python application/order_processor.py'

- What we will get:

============================================================
E-Commerce System Demo
============================================================

1. Setting up suppliers...

2. Adding products to inventory...

3. Creating customer accounts...

4. Setting up promotions...

5. Processing first order...
To: alice@email.com: Order 1 confirmed! Total: $1192.06
SMS to 555-0101: Order 1 confirmed
Order 1 created successfully!
  Total: $1192.06 (includes $26.60 shipping)
  Status: Pending

-> 8.Shipping an order...
To: alice@email.com: Order 1 status changed to Shipped
Order 1 shipped. Tracking: TRACK14793

6. Processing second order...
To: charlie@email.com: Order 2 confirmed! Total: $670.34
SMS to 555-0103: Order 2 confirmed
Order 2 created successfully!
  Total: $670.34 (includes $11.86 shipping)
  Status: Pending

-> 8.Shipping an order...
To: charlie@email.com: Order 2 status changed to Shipped
Order 2 shipped. Tracking: TRACK28031

7. Processing third order...
To: diana@email.com: Order 3 confirmed! Total: $403.69
SMS to 555-0104: Order 3 confirmed
Order 3 created successfully!
  Total: $403.69 (includes $15.22 shipping)
  Status: Pending

-> 8.Shipping an order...
To: diana@email.com: Order 3 status changed to Shipped
Order 3 shipped. Tracking: TRACK36986

9. Checking inventory status...
Found 3 low-stock products:
  - Laptop Pro 15: 14 units
  - Ergonomic Chair: 9 units
  - Standing Desk: 8 units

10. Generating sales report...
Total Sales: $2266.09
Total Orders: 3
  Electronics: $1749.88
  Furniture: $299.99
  Accessories: $69.98

11. Customer lifetime values...
Alice Smith (gold): $1192.06
Bob Jones (silver): $0.00
Charlie Brown (standard): $670.34
Diana Prince (bronze): $403.69

============================================================
Demo completed!
============================================================

# Services responsibility: Service Responsibilities

- *OrderService*: organize the entire order lifecycle, including creation, status updates (shipping, cancellation), and coordinating with other services like Inventory and Notifications.

- *PricingService*: calculates the final price of an order, apply all discount strategies and add taxes and shipping costs.

- *CustomerService*: manages customer data, includes all the creation, retrieval, loyalty point management, and the business logic for membership tier upgrades based on lifetime value.

- *InventoryService*: manages product stock, handles adding, restocking, and deducting inventory, and maintains an internal log of all stock changes.

- *ProductService*: manages the main product catalog, handles adding new products, updating prices, and querying for products like finding low-stock items.

- *ReportingService*: generates reports.

- *ShippingService*: manages all shipping logic, includes calculates shipping costs based on weight, method, and membership status, and it creates shipment records with tracking numbers.

- *TaxService*: calculates the tax for an order based on the customer's address.

- *SupplierService*:manages supplier information and warning reorder notifications to suppliers when stock is low.

- *PaymentService*: validates of payment information.

- *NotificationService*: manages all external communication, sends emails and SMS messages for order confirmations, status updates, and marketing campaigns.

# Type checking with mypy:
'mypy .'
Success: no issues found in 99 source files

# Test with unittest: 
'python -m unittest discover -s tests -p "test_*.py"'

Ran 301 tests in 0.282s

OK
# Need to improve: 
This application successfully runs the main workflow, with layered architecture. However, because of the time constraint, which means several areas are still need refactoring, may not fully follow to SOLID principles and the end-to-end integration testing is still not implemented.


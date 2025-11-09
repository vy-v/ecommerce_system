from enum import Enum

class OrderStatus(Enum):
    PENDING = "Pending"
    PAID = "Paid"
    SHIPPED = "Shipped"
    CANCELLED = "Cancelled"
    INTRANSIT = "In transit"
    DELIVERED = "Delivered"

from datetime import datetime
from typing import Dict, Any, List, Tuple

from domain.enums.order_status import OrderStatus
from domain.models.product import Product
from services.customer_service import CustomerService
from services.order_service import OrderService


class ReportingService:
    def __init__(
        self,
        customer_service: CustomerService,
        order_service: OrderService,
        products: Dict[int, Product],
    ):
        self._customer_service = customer_service
        self._order_service = order_service
        self._products = products

    def generate_sales_report(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        report: Dict[str, Any] = {
            "total_sales": 0.0,  
            "total_orders": 0,  
            "cancelled_orders": 0,  
            "products_sold": {},  
            "revenue_by_category": {}, 
            "top_customers": [],  
        }

        products_sold: Dict[int, int] = {}
        revenue_by_category: Dict[str, float] = {}

        for order in self._order_service.get_all_orders():
            if not getattr(order, "created_at", None):
                continue

            if start_date <= order.created_at <= end_date:
                if order.status != OrderStatus.CANCELLED:
                    report["total_sales"] += float(order.total_price.amount)
                    report["total_orders"] += 1

                    for item in order.items:
                        product = self._products.get(item.product_id)
                        if not product:
                            continue

                        products_sold[item.product_id] = products_sold.get(item.product_id, 0) + item.quantity

                        revenue = float(item.subtotal().amount)
                        category: str = getattr(product, "category", "Unknown")
                        revenue_by_category[category] = revenue_by_category.get(category, 0.0) + revenue
                else:
                    report["cancelled_orders"] += 1

        report["products_sold"] = products_sold
        report["revenue_by_category"] = dict(
            sorted(revenue_by_category.items(), key=lambda x: x[1], reverse=True)
        )

        top_customers: List[Tuple[int, float]] = []
        for customer in self._customer_service._customer_repo.list_all():
            ltv = self.get_customer_lifetime_value(customer.customer_id)
            top_customers.append((customer.customer_id, ltv))
        top_customers.sort(key=lambda x: x[1], reverse=True)
        report["top_customers"] = top_customers[:10]

        return report

    def get_customer_lifetime_value(self, customer_id: int) -> float:
        total_value: float = 0.0
        for order in self._order_service.get_all_orders():
            if order.customer_id == customer_id and order.status != OrderStatus.CANCELLED:
                total_value += float(order.total_price.amount)
        return total_value

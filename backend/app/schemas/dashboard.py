from datetime import date, datetime

from pydantic import BaseModel


class OverviewResponse(BaseModel):
    total_sales: float
    total_orders: int
    avg_order_amount: float
    unique_users: int


class TrendItem(BaseModel):
    date: date
    sales: float
    orders: int


class DistributionItem(BaseModel):
    name: str
    value: float


class FunnelResponse(BaseModel):
    browse: int
    add_to_cart: int
    order_submit: int
    paid: int


class OrderItem(BaseModel):
    order_no: str
    platform: str
    product_name: str
    category_name: str
    amount: float
    status: str
    created_at: datetime

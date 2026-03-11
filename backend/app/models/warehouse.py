from datetime import datetime

from sqlalchemy import JSON, Date, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class OdsOrder(Base):
    __tablename__ = "ods_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(String(30), nullable=False)
    product_id: Mapped[str] = mapped_column(String(30), nullable=False)
    platform: Mapped[str] = mapped_column(String(20), nullable=False)
    total_amount: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    raw_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    ingested_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class DwdOrder(Base):
    __tablename__ = "dwd_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(String(30), nullable=False)
    product_id: Mapped[str] = mapped_column(String(30), nullable=False)
    category_id: Mapped[int] = mapped_column(Integer, nullable=False)
    shop_id: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    area_id: Mapped[int] = mapped_column(Integer, nullable=False, default=1000)
    order_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    payment_method: Mapped[str] = mapped_column(String(20), nullable=False, default="online")
    platform: Mapped[str] = mapped_column(String(20), nullable=False)
    loaded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class DwsDailySales(Base):
    __tablename__ = "dws_daily_sales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    date: Mapped[Date] = mapped_column(Date, nullable=False, index=True)
    platform: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    total_orders: Mapped[int] = mapped_column(Integer, nullable=False)
    total_amount: Mapped[float] = mapped_column(Float, nullable=False)
    avg_order_amount: Mapped[float] = mapped_column(Float, nullable=False)
    unique_users: Mapped[int] = mapped_column(Integer, nullable=False)


class AdsSalesDashboard(Base):
    __tablename__ = "ads_sales_dashboard"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    date: Mapped[Date] = mapped_column(Date, nullable=False, index=True)
    platform: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    total_sales: Mapped[float] = mapped_column(Float, nullable=False)
    order_count: Mapped[int] = mapped_column(Integer, nullable=False)
    user_count: Mapped[int] = mapped_column(Integer, nullable=False)

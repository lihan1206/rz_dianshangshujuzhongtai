from datetime import date, datetime, time

from sqlalchemy import Date, distinct, func, select
from sqlalchemy.orm import Session

from app.models import AdsSalesDashboard, Category, DwdOrder, DwsDailySales, Product
from app.schemas.dashboard import DistributionItem, FunnelResponse, OrderItem, OverviewResponse, TrendItem


def _apply_dwd_filters(query, start_date: date | None, end_date: date | None, platform: str | None):
    if start_date:
        query = query.where(DwdOrder.order_time >= datetime.combine(start_date, time.min))
    if end_date:
        query = query.where(DwdOrder.order_time <= datetime.combine(end_date, time.max))
    if platform and platform != "all":
        query = query.where(DwdOrder.platform == platform)
    return query


def _apply_dws_filters(query, start_date: date | None, end_date: date | None, platform: str | None):
    if start_date:
        query = query.where(DwsDailySales.date >= start_date)
    if end_date:
        query = query.where(DwsDailySales.date <= end_date)
    if platform and platform != "all":
        query = query.where(DwsDailySales.platform == platform)
    return query


def _apply_ads_filters(query, start_date: date | None, end_date: date | None, platform: str | None):
    if start_date:
        query = query.where(AdsSalesDashboard.date >= start_date)
    if end_date:
        query = query.where(AdsSalesDashboard.date <= end_date)
    if platform and platform != "all":
        query = query.where(AdsSalesDashboard.platform == platform)
    return query


def get_overview(
    db: Session, start_date: date | None = None, end_date: date | None = None, platform: str | None = None
) -> OverviewResponse:
    amount_orders_query = select(
        func.coalesce(func.sum(DwsDailySales.total_amount), 0.0),
        func.coalesce(func.sum(DwsDailySales.total_orders), 0),
    )
    amount_orders_query = _apply_dws_filters(amount_orders_query, start_date, end_date, platform)
    total_sales, total_orders = db.execute(amount_orders_query).one()
    total_sales = float(total_sales or 0)
    total_orders = int(total_orders or 0)

    unique_users_query = select(func.count(distinct(DwdOrder.user_id)))
    unique_users_query = _apply_dwd_filters(unique_users_query, start_date, end_date, platform)
    unique_users = int(db.execute(unique_users_query).scalar_one() or 0)

    avg_order_amount = float(total_sales / total_orders) if total_orders else 0.0
    return OverviewResponse(
        total_sales=round(total_sales, 2),
        total_orders=int(total_orders),
        avg_order_amount=round(avg_order_amount, 2),
        unique_users=unique_users,
    )


def get_trend(
    db: Session, start_date: date | None = None, end_date: date | None = None, platform: str | None = None
) -> list[TrendItem]:
    query = (
        select(
            DwsDailySales.date,
            func.coalesce(func.sum(DwsDailySales.total_amount), 0.0).label("sales"),
            func.coalesce(func.sum(DwsDailySales.total_orders), 0).label("orders"),
        )
        .group_by(DwsDailySales.date)
        .order_by(DwsDailySales.date)
    )
    query = _apply_dws_filters(query, start_date, end_date, platform)

    rows = db.execute(query).all()
    return [TrendItem(date=row.date, sales=round(float(row.sales), 2), orders=int(row.orders)) for row in rows]


def get_category_distribution(
    db: Session, start_date: date | None = None, end_date: date | None = None, platform: str | None = None
) -> list[DistributionItem]:
    query = (
        select(
            AdsSalesDashboard.category,
            func.coalesce(func.sum(AdsSalesDashboard.total_sales), 0.0).label("total"),
        )
        .group_by(AdsSalesDashboard.category)
        .order_by(func.coalesce(func.sum(AdsSalesDashboard.total_sales), 0.0).desc())
    )
    query = _apply_ads_filters(query, start_date, end_date, platform)
    rows = db.execute(query).all()
    return [DistributionItem(name=row.category, value=round(float(row.total), 2)) for row in rows]


def get_platform_distribution(
    db: Session, start_date: date | None = None, end_date: date | None = None, platform: str | None = None
) -> list[DistributionItem]:
    query = (
        select(
            DwsDailySales.platform,
            func.coalesce(func.sum(DwsDailySales.total_amount), 0.0).label("total"),
        )
        .group_by(DwsDailySales.platform)
        .order_by(func.coalesce(func.sum(DwsDailySales.total_amount), 0.0).desc())
    )
    query = _apply_dws_filters(query, start_date, end_date, platform)
    rows = db.execute(query).all()
    return [DistributionItem(name=row.platform, value=round(float(row.total), 2)) for row in rows]


def get_funnel(
    db: Session, start_date: date | None = None, end_date: date | None = None, platform: str | None = None
) -> FunnelResponse:
    paid_query = select(func.count(DwdOrder.id))
    paid_query = _apply_dwd_filters(paid_query, start_date, end_date, platform)
    paid = int(db.execute(paid_query).scalar_one() or 0)

    order_submit = int(paid * 1.12)
    add_to_cart = int(order_submit * 1.3)
    browse = int(add_to_cart * 2.2)
    return FunnelResponse(
        browse=browse,
        add_to_cart=add_to_cart,
        order_submit=order_submit,
        paid=paid,
    )


def get_recent_orders(
    db: Session,
    limit: int = 20,
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = None,
) -> list[OrderItem]:
    query = select(DwdOrder).order_by(DwdOrder.order_time.desc()).limit(limit)
    query = _apply_dwd_filters(query, start_date, end_date, platform)
    rows = list(db.scalars(query).all())

    products = {product.id: product for product in db.scalars(select(Product)).all()}
    categories = {item.id: item for item in db.scalars(select(Category)).all()}

    result: list[OrderItem] = []
    for item in rows:
        product_name = "未知商品"
        category_name = "未知类目"
        try:
            product = products.get(int(item.product_id))
            if product:
                product_name = product.name
                category = categories.get(product.category_id)
                if category:
                    category_name = category.name
        except ValueError:
            pass

        result.append(
            OrderItem(
                order_no=item.order_id,
                platform=item.platform,
                product_name=product_name,
                category_name=category_name,
                amount=round(float(item.amount), 2),
                status="delivered",
                created_at=item.order_time,
            )
        )

    return result

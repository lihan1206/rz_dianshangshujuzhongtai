import random
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models import Category, DataSource, Order, Product, User, UserRole


def _ensure_user_roles(db: Session, users: list[User]) -> None:
    default_permissions = {
        "admin": {"dashboard": True, "data_source": True, "etl": True, "ops_log": True},
        "ops": {"dashboard": True, "data_source": True, "etl": True, "ops_log": True},
        "sales": {"dashboard": True, "data_source": False, "etl": False, "ops_log": False},
        "analyst": {"dashboard": True, "data_source": False, "etl": True, "ops_log": False},
    }
    for user in users:
        existing = db.scalar(select(UserRole).where(UserRole.user_id == user.id))
        if existing:
            existing.role = user.role
            existing.permission_json = default_permissions.get(user.role, {"dashboard": True})
        else:
            db.add(
                UserRole(
                    user_id=user.id,
                    role=user.role,
                    permission_json=default_permissions.get(user.role, {"dashboard": True}),
                )
            )


def _ensure_default_data_sources(db: Session) -> None:
    mapping = {
        "淘宝订单同步任务": ("taobao", "internal://orders?platform=taobao", "0 */2 * * *", "每2小时同步一次订单与退款数据"),
        "京东商品同步任务": ("jd", "internal://orders?platform=jd", "30 */4 * * *", "每4小时拉取商品和库存信息"),
        "拼多多用户行为同步": ("pinduoduo", "internal://orders?platform=pinduoduo", "*/30 * * * *", "历史数据补录中，暂时暂停"),
    }

    for name, (platform, endpoint, cron, remark) in mapping.items():
        item = db.scalar(select(DataSource).where(DataSource.name == name))
        status = "paused" if platform == "pinduoduo" else "active"
        if item:
            item.platform = platform
            item.endpoint = endpoint
            item.schedule_cron = cron
            item.status = status
            item.remark = remark
        else:
            db.add(
                DataSource(
                    name=name,
                    platform=platform,
                    endpoint=endpoint,
                    schedule_cron=cron,
                    status=status,
                    remark=remark,
                )
            )


def seed_data(db: Session) -> None:
    existing_users = list(db.scalars(select(User)).all())
    if existing_users:
        _ensure_user_roles(db, existing_users)
        _ensure_default_data_sources(db)
        db.commit()
        return

    users = [
        User(username="admin", password_hash=get_password_hash("123456"), role="admin"),
        User(username="ops", password_hash=get_password_hash("123456"), role="ops"),
        User(username="sales", password_hash=get_password_hash("123456"), role="sales"),
        User(username="analyst", password_hash=get_password_hash("123456"), role="analyst"),
    ]
    db.add_all(users)
    db.flush()
    _ensure_user_roles(db, users)

    category_names = ["手机数码", "家用电器", "美妆个护", "服饰箱包", "食品生鲜"]
    categories = [Category(name=name) for name in category_names]
    db.add_all(categories)
    db.flush()

    products: list[Product] = []
    for i in range(1, 26):
        category = random.choice(categories)
        products.append(
            Product(
                name=f"{category.name}商品{i}",
                sku=f"SKU{i:05d}",
                category_id=category.id,
                price=round(random.uniform(49, 2999), 2),
                stock=random.randint(20, 500),
            )
        )
    db.add_all(products)
    db.flush()

    platforms = ["taobao", "jd", "pinduoduo", "self"]
    statuses = ["paid", "shipped", "delivered"]
    now = datetime.utcnow()

    orders: list[Order] = []
    for i in range(1, 601):
        product = random.choice(products)
        user = random.choice(users)
        quantity = random.randint(1, 3)
        amount = round(product.price * quantity * random.uniform(0.85, 1.0), 2)
        created_at = now - timedelta(days=random.randint(0, 45), hours=random.randint(0, 23))
        orders.append(
            Order(
                order_no=f"ORD{now:%Y%m}{i:06d}",
                user_id=user.id,
                product_id=product.id,
                platform=random.choice(platforms),
                status=random.choice(statuses),
                amount=amount,
                created_at=created_at,
            )
        )
    db.add_all(orders)

    _ensure_default_data_sources(db)
    db.commit()

import time

from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app.core.logging import logger
from app.db.base import Base
from app.db.seed import seed_data
from app.db.session import SessionLocal, engine
from app.services.etl_service import run_etl_pipeline


def init_db(max_retries: int = 25, retry_interval: int = 3) -> None:
    for attempt in range(1, max_retries + 1):
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            Base.metadata.create_all(bind=engine)
            with SessionLocal() as db:
                seed_data(db)
                run_etl_pipeline(db, mode="full", operator=None)
            logger.info("数据库初始化完成")
            return
        except OperationalError as exc:
            logger.warning("数据库尚未就绪，第 %s 次重试：%s", attempt, exc)
            time.sleep(retry_interval)

    raise RuntimeError("数据库连接失败，超过最大重试次数")

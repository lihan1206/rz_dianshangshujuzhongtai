from contextlib import asynccontextmanager
from time import perf_counter

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from sqlalchemy import func, select

from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import logger, setup_logging
from app.core.metrics import (
    APP_INFO,
    REQUEST_COUNT,
    REQUEST_LATENCY,
    render_metrics,
)
from app.core.scheduler import start_scheduler, stop_scheduler
from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.models import DataSource, Order, User

setup_logging()
settings = get_settings()


def _init_metrics():
    """初始化应用指标信息"""
    APP_INFO.info({
        "app_name": settings.app_name,
        "version": "1.0.0",
        "environment": settings.app_env,
    })


def _update_business_metrics():
    """更新业务指标"""
    from app.core.metrics import ACTIVE_USERS, DATA_SOURCE_STATUS, TOTAL_ORDERS, TOTAL_SALES

    db = SessionLocal()
    try:
        # 更新活跃用户数
        active_users = db.scalar(select(func.count(User.id)).where(User.is_active == True)) or 0
        ACTIVE_USERS.set(active_users)

        # 更新订单总数
        total_orders = db.scalar(select(func.count(Order.id))) or 0
        TOTAL_ORDERS.set(total_orders)

        # 更新总销售额
        total_sales = db.scalar(select(func.coalesce(func.sum(Order.amount), 0))) or 0
        TOTAL_SALES.set(float(total_sales))

        # 更新数据源状态
        data_sources = db.scalars(select(DataSource)).all()
        for source in data_sources:
            status_value = 1 if source.status == "active" else 0
            DATA_SOURCE_STATUS.labels(source_name=source.name).set(status_value)

    except Exception as e:
        logger.error(f"更新业务指标失败: {e}")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    _init_metrics()
    _update_business_metrics()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    started = perf_counter()
    response = await call_next(request)
    elapsed = perf_counter() - started
    path = request.url.path
    REQUEST_COUNT.labels(method=request.method, path=path, status=str(response.status_code)).inc()
    REQUEST_LATENCY.labels(method=request.method, path=path).observe(elapsed)
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"message": exc.detail})


@app.exception_handler(Exception)
async def global_exception_handler(_: Request, exc: Exception):
    logger.exception("服务内部异常: %s", exc)
    return JSONResponse(status_code=500, content={"message": "系统开小差了，请稍后再试"})


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "message": "服务运行正常"}


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=render_metrics(), media_type="text/plain; version=0.0.4")


app.include_router(api_router)

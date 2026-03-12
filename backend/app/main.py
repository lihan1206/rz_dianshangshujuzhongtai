import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from time import perf_counter

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from sqlalchemy import func, select

from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import logger, setup_logging
from app.core.metrics import (
    ACTIVE_USERS,
    API_ERROR_RATE,
    REQUEST_COUNT,
    REQUEST_LATENCY,
    SCHEDULER_TASKS_RUNNING,
    TOTAL_ORDERS,
    TOTAL_SALES_AMOUNT,
    render_metrics,
)
from app.core.scheduler import scheduler, start_scheduler, stop_scheduler
from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.models import Order, User

setup_logging()
settings = get_settings()


async def _update_gauge_metrics() -> None:
    while True:
        try:
            with SessionLocal() as db:
                active_threshold = datetime.utcnow() - timedelta(hours=24)
                active_users = db.scalar(
                    select(func.count(User.id)).where(User.last_login >= active_threshold)
                ) or 0
                ACTIVE_USERS.set(active_users)

                total_orders = db.scalar(select(func.count(Order.id))) or 0
                TOTAL_ORDERS.set(total_orders)

                total_sales = db.scalar(select(func.coalesce(func.sum(Order.amount), 0))) or 0
                TOTAL_SALES_AMOUNT.set(float(total_sales))

                running_tasks = len(scheduler.get_jobs())
                SCHEDULER_TASKS_RUNNING.set(running_tasks)

                total_requests = sum(
                    REQUEST_COUNT.labels(method=m, path=p, status=s)._value.get()
                    for m in ["GET", "POST", "PUT", "DELETE"]
                    for p in ["/"]
                    for s in ["200", "500"]
                ) or 1
                error_requests = sum(
                    REQUEST_COUNT.labels(method=m, path=p, status=s)._value.get()
                    for m in ["GET", "POST", "PUT", "DELETE"]
                    for p in ["/"]
                    for s in ["500", "400", "401", "403", "404"]
                ) or 0
                if total_requests > 0:
                    API_ERROR_RATE.set(error_requests / total_requests)
        except Exception as exc:
            logger.debug("更新指标失败: %s", exc)
        await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    start_scheduler()
    task = asyncio.create_task(_update_gauge_metrics())
    yield
    task.cancel()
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

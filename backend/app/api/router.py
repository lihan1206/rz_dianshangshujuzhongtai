from fastapi import APIRouter

from app.api.auth import router as auth_router
from app.api.dashboard import router as dashboard_router
from app.api.data_source import router as data_source_router
from app.api.etl import router as etl_router
from app.api.monitor import router as monitor_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(dashboard_router)
api_router.include_router(data_source_router)
api_router.include_router(etl_router)
api_router.include_router(monitor_router)

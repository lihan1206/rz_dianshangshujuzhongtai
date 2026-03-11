from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models import AdsSalesDashboard, DataSource, DwdOrder, DwsDailySales, OdsOrder, User
from app.schemas.etl import EtlJobResponse, EtlRunRequest, QualityReportResponse
from app.services.etl_service import collect_from_data_source, latest_quality_report, list_jobs, run_etl_pipeline

router = APIRouter(prefix="/api/etl", tags=["采集与ETL"])


@router.post("/run", response_model=EtlJobResponse)
def run_etl(
    payload: EtlRunRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(["admin", "ops", "analyst"])),
) -> EtlJobResponse:
    mode = payload.mode if payload.mode in {"full", "incremental"} else "full"
    job = run_etl_pipeline(db, mode=mode, operator=user)
    return EtlJobResponse.model_validate(job)


@router.post("/collect/{data_source_id}", response_model=EtlJobResponse)
def run_collection(
    data_source_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(["admin", "ops"])),
) -> EtlJobResponse:
    job = collect_from_data_source(db, source_id=data_source_id, operator=user)
    return EtlJobResponse.model_validate(job)


@router.get("/jobs", response_model=list[EtlJobResponse])
def get_jobs(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[EtlJobResponse]:
    jobs = list_jobs(db, limit=limit)
    return [EtlJobResponse.model_validate(item) for item in jobs]


@router.get("/quality-latest", response_model=QualityReportResponse)
def get_quality_report(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> QualityReportResponse:
    report = latest_quality_report(db)
    return QualityReportResponse(**report)


@router.get("/layers-overview")
def layers_overview(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> dict:
    active_sources = db.scalar(select(func.count(DataSource.id)).where(DataSource.status == "active")) or 0
    return {
        "ods_count": int(db.scalar(select(func.count(OdsOrder.id))) or 0),
        "dwd_count": int(db.scalar(select(func.count(DwdOrder.id))) or 0),
        "dws_count": int(db.scalar(select(func.count(DwsDailySales.id))) or 0),
        "ads_count": int(db.scalar(select(func.count(AdsSalesDashboard.id))) or 0),
        "active_sources": int(active_sources),
    }

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models import EtlJobRun, User

router = APIRouter(prefix="/api/monitor", tags=["监控与告警"])


@router.get("/alerts")
def alerts(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin", "ops", "analyst"])),
) -> dict:
    since = datetime.utcnow() - timedelta(days=1)
    failed_jobs = list(
        db.scalars(
            select(EtlJobRun)
            .where(EtlJobRun.status == "failed", EtlJobRun.started_at >= since)
            .order_by(EtlJobRun.started_at.desc())
            .limit(20)
        ).all()
    )

    warning_jobs = list(
        db.scalars(
            select(EtlJobRun)
            .where(EtlJobRun.started_at >= since)
            .order_by(EtlJobRun.started_at.desc())
            .limit(30)
        ).all()
    )

    warnings = []
    for job in warning_jobs:
        report = job.quality_report or {}
        for text in report.get("warnings", []):
            warnings.append(
                {
                    "level": "warning",
                    "job_name": job.job_name,
                    "time": job.started_at,
                    "message": text,
                }
            )

    failed = [
        {
            "level": "critical",
            "job_name": item.job_name,
            "time": item.started_at,
            "message": item.message or "任务执行失败",
        }
        for item in failed_jobs
    ]

    return {"alerts": failed + warnings}


@router.get("/system")
def system_status(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> dict:
    total_jobs = int(db.scalar(select(func.count(EtlJobRun.id))) or 0)
    failed_jobs = int(db.scalar(select(func.count(EtlJobRun.id)).where(EtlJobRun.status == "failed")) or 0)
    return {
        "total_jobs": total_jobs,
        "failed_jobs": failed_jobs,
        "health": "warning" if failed_jobs > 0 else "ok",
        "message": "系统运行稳定" if failed_jobs == 0 else "存在失败任务，请及时处理",
    }

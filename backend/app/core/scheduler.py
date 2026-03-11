from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select

from app.core.logging import logger
from app.db.session import SessionLocal
from app.models import DataSource, User
from app.services.etl_service import collect_from_data_source, run_etl_pipeline

scheduler = BackgroundScheduler(timezone="Asia/Shanghai")


def _run_collect_job(source_id: int) -> None:
    with SessionLocal() as db:
        operator = db.scalar(select(User).where(User.username == "admin"))
        try:
            collect_from_data_source(db, source_id=source_id, operator=operator)
            run_etl_pipeline(db, mode="incremental", operator=operator)
            logger.info("定时任务执行完成: data_source_id=%s", source_id)
        except Exception as exc:
            logger.exception("定时任务执行失败: data_source_id=%s, err=%s", source_id, exc)


def _register_jobs() -> None:
    with SessionLocal() as db:
        sources = list(db.scalars(select(DataSource).where(DataSource.status == "active")).all())

    for source in sources:
        job_id = f"collect_source_{source.id}"
        try:
            trigger = CronTrigger.from_crontab(source.schedule_cron)
            scheduler.add_job(
                _run_collect_job,
                trigger=trigger,
                args=[source.id],
                id=job_id,
                replace_existing=True,
                misfire_grace_time=120,
                coalesce=True,
            )
        except Exception as exc:
            logger.warning("跳过无效调度表达式: %s (%s)", source.schedule_cron, exc)


def start_scheduler() -> None:
    if scheduler.running:
        return
    _register_jobs()
    scheduler.start()
    logger.info("定时调度器已启动，任务数=%s", len(scheduler.get_jobs()))


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("定时调度器已停止")

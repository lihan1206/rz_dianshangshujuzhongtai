from __future__ import annotations

from datetime import datetime
from time import perf_counter
from urllib.parse import parse_qs, urlparse

import pandas as pd
import requests
from sqlalchemy import Date, distinct, func, select
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.core.metrics import (
    ETL_QUALITY_ISSUES,
    ETL_RECORDS_PROCESSED,
    ETL_RUN_COUNT,
    ETL_RUN_DURATION,
)
from app.models import (
    AdsSalesDashboard,
    Category,
    DataSource,
    DwdOrder,
    DwsDailySales,
    EtlJobRun,
    OdsOrder,
    OperationLog,
    Order,
    Product,
    User,
)

DEFAULT_COLUMNS = [
    "order_id",
    "user_id",
    "product_id",
    "platform",
    "total_amount",
    "status",
    "created_at",
    "updated_at",
]


def _to_json_value(value):
    if isinstance(value, (datetime, pd.Timestamp)):
        return value.isoformat()
    return value


def _to_json_payload(data: dict) -> dict:
    return {key: _to_json_value(value) for key, value in data.items()}


def _safe_to_datetime(value) -> datetime:
    if isinstance(value, datetime):
        return value
    return pd.to_datetime(value, errors="coerce").to_pydatetime()


def _create_job(db: Session, job_name: str, mode: str, message: str | None = None) -> EtlJobRun:
    job = EtlJobRun(job_name=job_name, mode=mode, status="running", message=message or "任务开始执行")
    db.add(job)
    db.commit()
    db.refresh(job)
    # 存储开始时间用于计算耗时
    job._started_at_perf = perf_counter()
    return job


def _finish_job(
    db: Session,
    job: EtlJobRun,
    status: str,
    total_input: int,
    total_output: int,
    error_count: int,
    quality_report: dict,
    message: str,
) -> EtlJobRun:
    job.status = status
    job.finished_at = datetime.utcnow()
    job.total_input = total_input
    job.total_output = total_output
    job.error_count = error_count
    job.quality_report = quality_report
    job.message = message
    db.add(job)
    db.commit()
    db.refresh(job)

    # 记录 ETL 执行指标
    ETL_RUN_COUNT.labels(job_name=job.job_name, status=status).inc()

    # 记录执行耗时
    if hasattr(job, "_started_at_perf"):
        duration = perf_counter() - job._started_at_perf
        ETL_RUN_DURATION.labels(job_name=job.job_name).observe(duration)

    # 记录处理记录数
    ETL_RECORDS_PROCESSED.labels(job_name=job.job_name, operation="input").inc(total_input)
    ETL_RECORDS_PROCESSED.labels(job_name=job.job_name, operation="output").inc(total_output)

    # 记录数据质量问题
    if quality_report:
        if quality_report.get("duplicate_count", 0) > 0:
            ETL_QUALITY_ISSUES.labels(job_name=job.job_name, issue_type="duplicate").inc(
                quality_report["duplicate_count"]
            )
        if quality_report.get("missing_count", 0) > 0:
            ETL_QUALITY_ISSUES.labels(job_name=job.job_name, issue_type="missing_field").inc(
                quality_report["missing_count"]
            )
        if quality_report.get("invalid_amount_count", 0) > 0:
            ETL_QUALITY_ISSUES.labels(job_name=job.job_name, issue_type="invalid_amount").inc(
                quality_report["invalid_amount_count"]
            )
        if quality_report.get("invalid_time_count", 0) > 0:
            ETL_QUALITY_ISSUES.labels(job_name=job.job_name, issue_type="invalid_time").inc(
                quality_report["invalid_time_count"]
            )

    return job


def _write_operation_log(
    db: Session,
    user: User | None,
    module: str,
    action: str,
    target: str,
    detail: str,
) -> None:
    log = OperationLog(
        user_id=user.id if user else None,
        username=user.username if user else None,
        module=module,
        action=action,
        target=target,
        detail=detail,
    )
    db.add(log)
    db.commit()


def _fetch_from_internal_orders(db: Session, platform: str | None = None) -> list[dict]:
    query = select(Order)
    if platform and platform != "all":
        query = query.where(Order.platform == platform)
    orders = db.scalars(query).all()

    records = []
    for item in orders:
        records.append(
            {
                "order_id": item.order_no,
                "user_id": str(item.user_id),
                "product_id": str(item.product_id),
                "platform": item.platform,
                "total_amount": float(item.amount),
                "status": item.status,
                "created_at": item.created_at.isoformat(),
                "updated_at": item.created_at.isoformat(),
            }
        )
    return records


def _fetch_data_source_records(db: Session, source: DataSource) -> list[dict]:
    endpoint = source.endpoint.strip()
    if endpoint.startswith("internal://orders"):
        parsed = urlparse(endpoint)
        platform = parse_qs(parsed.query).get("platform", [source.platform])[0]
        return _fetch_from_internal_orders(db, platform=platform)

    response = requests.get(endpoint, timeout=15)
    response.raise_for_status()
    payload = response.json()

    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get("data"), list):
        return payload["data"]

    raise ValueError("数据源返回格式错误，必须为数组或包含 data 数组")


def _normalize_records(raw_records: list[dict], default_platform: str) -> tuple[list[dict], dict]:
    if not raw_records:
        return [], {
            "raw_count": 0,
            "clean_count": 0,
            "duplicate_count": 0,
            "missing_count": 0,
            "invalid_amount_count": 0,
            "invalid_time_count": 0,
        }

    df = pd.DataFrame(raw_records)
    for column in DEFAULT_COLUMNS:
        if column not in df.columns:
            df[column] = None

    df = df[DEFAULT_COLUMNS].copy()
    df["platform"] = df["platform"].fillna(default_platform).astype(str)
    df["status"] = df["status"].fillna("paid").astype(str)
    df["user_id"] = df["user_id"].fillna("").astype(str)
    df["product_id"] = df["product_id"].fillna("").astype(str)
    df["order_id"] = df["order_id"].fillna("").astype(str)

    raw_count = len(df)
    duplicate_count = int(df.duplicated(subset=["order_id"]).sum())
    df = df.drop_duplicates(subset=["order_id"], keep="last")

    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")
    invalid_amount_count = int(df["total_amount"].isna().sum() + (df["total_amount"] <= 0).sum())

    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["updated_at"] = pd.to_datetime(df["updated_at"], errors="coerce")
    invalid_time_count = int(df["created_at"].isna().sum() + df["updated_at"].isna().sum())

    required_missing = (
        (df["order_id"].str.strip() == "")
        | (df["user_id"].str.strip() == "")
        | (df["product_id"].str.strip() == "")
    )
    missing_count = int(required_missing.sum())

    clean_df = df[
        (~required_missing)
        & (df["total_amount"].notna())
        & (df["total_amount"] > 0)
        & (df["created_at"].notna())
        & (df["updated_at"].notna())
    ].copy()

    clean_records = []
    for row in clean_df.to_dict(orient="records"):
        clean_records.append(
            {
                "order_id": row["order_id"],
                "user_id": str(row["user_id"]),
                "product_id": str(row["product_id"]),
                "platform": row["platform"],
                "total_amount": float(row["total_amount"]),
                "status": row["status"],
                "created_at": _safe_to_datetime(row["created_at"]),
                "updated_at": _safe_to_datetime(row["updated_at"]),
            }
        )

    quality_report = {
        "raw_count": raw_count,
        "clean_count": len(clean_records),
        "duplicate_count": duplicate_count,
        "missing_count": missing_count,
        "invalid_amount_count": invalid_amount_count,
        "invalid_time_count": invalid_time_count,
        "warnings": [
            warning
            for warning in [
                "存在重复订单，已自动去重" if duplicate_count else "",
                "存在空字段记录，已剔除" if missing_count else "",
                "存在非法金额记录，已剔除" if invalid_amount_count else "",
                "存在时间格式异常记录，已剔除" if invalid_time_count else "",
            ]
            if warning
        ],
    }
    return clean_records, quality_report


def _upsert_ods(db: Session, records: list[dict]) -> tuple[int, int]:
    if not records:
        return 0, 0

    order_ids = [item["order_id"] for item in records]
    existing_ids = {
        row[0]
        for row in db.execute(select(OdsOrder.order_id).where(OdsOrder.order_id.in_(order_ids))).all()
    }

    inserted = 0
    updated = 0
    for item in records:
        current = db.scalar(select(OdsOrder).where(OdsOrder.order_id == item["order_id"]))
        payload = {
            "order_id": item["order_id"],
            "user_id": item["user_id"],
            "product_id": item["product_id"],
            "platform": item["platform"],
            "total_amount": item["total_amount"],
            "status": item["status"],
            "created_at": item["created_at"],
            "updated_at": item["updated_at"],
            "raw_payload": _to_json_payload(item),
            "ingested_at": datetime.utcnow(),
        }

        if item["order_id"] in existing_ids and current:
            for key, value in payload.items():
                setattr(current, key, value)
            updated += 1
        else:
            db.add(OdsOrder(**payload))
            inserted += 1

    db.commit()
    return inserted, updated


def collect_from_data_source(db: Session, source_id: int, operator: User | None = None) -> EtlJobRun:
    source = db.get(DataSource, source_id)
    if not source:
        raise ValueError("数据源不存在")

    if source.status != "active":
        raise ValueError("数据源非运行状态，无法执行采集")

    job = _create_job(db, job_name=f"collect:{source.name}", mode="collect", message="开始采集数据")

    try:
        raw_records = _fetch_data_source_records(db, source)
        clean_records, quality_report = _normalize_records(raw_records, source.platform)
        inserted, updated = _upsert_ods(db, clean_records)

        message = f"采集完成：新增 {inserted} 条，更新 {updated} 条"
        _finish_job(
            db,
            job,
            status="success",
            total_input=len(raw_records),
            total_output=len(clean_records),
            error_count=quality_report["missing_count"] + quality_report["invalid_amount_count"],
            quality_report=quality_report,
            message=message,
        )
        _write_operation_log(
            db,
            user=operator,
            module="collector",
            action="run",
            target=source.name,
            detail=message,
        )
        return job
    except Exception as exc:
        db.rollback()
        logger.exception("采集任务失败: %s", exc)
        _finish_job(
            db,
            job,
            status="failed",
            total_input=0,
            total_output=0,
            error_count=1,
            quality_report={"warnings": [str(exc)]},
            message=f"采集失败：{exc}",
        )
        _write_operation_log(
            db,
            user=operator,
            module="collector",
            action="run_failed",
            target=source.name,
            detail=str(exc),
        )
        raise


def _load_order_snapshot_to_ods(db: Session) -> int:
    records = _fetch_from_internal_orders(db, platform=None)
    clean_records, _ = _normalize_records(records, default_platform="all")
    inserted, _ = _upsert_ods(db, clean_records)
    return inserted


def _rebuild_dwd(db: Session, mode: str) -> tuple[int, int]:
    source_query = select(OdsOrder)
    if mode == "incremental":
        latest_success = db.scalar(
            select(func.max(EtlJobRun.finished_at)).where(EtlJobRun.job_name == "etl_pipeline", EtlJobRun.status == "success")
        )
        if latest_success:
            source_query = source_query.where(OdsOrder.ingested_at >= latest_success)

    ods_orders = list(db.scalars(source_query).all())
    if not ods_orders:
        return 0, 0

    product_map = {str(product.id): product for product in db.scalars(select(Product)).all()}
    existing = {item.order_id: item for item in db.scalars(select(DwdOrder).where(DwdOrder.order_id.in_([x.order_id for x in ods_orders]))).all()}

    loaded = 0
    errors = 0
    for ods in ods_orders:
        product = product_map.get(str(ods.product_id))
        if not product:
            errors += 1
            continue

        payload = {
            "order_id": ods.order_id,
            "user_id": str(ods.user_id),
            "product_id": str(ods.product_id),
            "category_id": product.category_id,
            "shop_id": 1,
            "area_id": 1000,
            "order_time": ods.created_at,
            "amount": float(ods.total_amount),
            "payment_method": "online",
            "platform": ods.platform,
            "loaded_at": datetime.utcnow(),
        }

        if ods.order_id in existing:
            current = existing[ods.order_id]
            for key, value in payload.items():
                setattr(current, key, value)
        else:
            db.add(DwdOrder(**payload))
        loaded += 1

    db.commit()
    return loaded, errors


def _rebuild_dws_ads(db: Session) -> tuple[int, int]:
    db.query(DwsDailySales).delete()
    db.query(AdsSalesDashboard).delete()
    db.commit()

    dws_rows = db.execute(
        select(
            func.cast(DwdOrder.order_time, Date).label("date"),
            DwdOrder.platform,
            func.count(DwdOrder.id).label("total_orders"),
            func.coalesce(func.sum(DwdOrder.amount), 0).label("total_amount"),
            func.coalesce(func.avg(DwdOrder.amount), 0).label("avg_order_amount"),
            func.count(distinct(DwdOrder.user_id)).label("unique_users"),
        )
        .group_by(func.cast(DwdOrder.order_time, Date), DwdOrder.platform)
        .order_by(func.cast(DwdOrder.order_time, Date))
    ).all()

    for row in dws_rows:
        db.add(
            DwsDailySales(
                date=row.date,
                platform=row.platform,
                total_orders=int(row.total_orders),
                total_amount=float(row.total_amount),
                avg_order_amount=float(row.avg_order_amount),
                unique_users=int(row.unique_users),
            )
        )

    ads_rows = db.execute(
        select(
            func.cast(DwdOrder.order_time, Date).label("date"),
            DwdOrder.platform,
            Category.name.label("category"),
            func.coalesce(func.sum(DwdOrder.amount), 0).label("total_sales"),
            func.count(DwdOrder.id).label("order_count"),
            func.count(distinct(DwdOrder.user_id)).label("user_count"),
        )
        .join(Category, Category.id == DwdOrder.category_id)
        .group_by(func.cast(DwdOrder.order_time, Date), DwdOrder.platform, Category.name)
        .order_by(func.cast(DwdOrder.order_time, Date))
    ).all()

    for row in ads_rows:
        db.add(
            AdsSalesDashboard(
                date=row.date,
                platform=row.platform,
                category=row.category,
                total_sales=float(row.total_sales),
                order_count=int(row.order_count),
                user_count=int(row.user_count),
            )
        )

    db.commit()
    return len(dws_rows), len(ads_rows)


def run_etl_pipeline(db: Session, mode: str = "full", operator: User | None = None) -> EtlJobRun:
    job = _create_job(db, job_name="etl_pipeline", mode=mode, message="开始执行ETL")

    try:
        if db.scalar(select(func.count(OdsOrder.id))) == 0:
            _load_order_snapshot_to_ods(db)

        loaded, errors = _rebuild_dwd(db, mode=mode)
        dws_count, ads_count = _rebuild_dws_ads(db)

        quality_report = {
            "dwd_loaded": loaded,
            "dws_rows": dws_count,
            "ads_rows": ads_count,
            "warnings": ["部分记录商品映射失败，已跳过"] if errors else [],
        }
        message = f"ETL执行完成：DWD={loaded}，DWS={dws_count}，ADS={ads_count}"
        _finish_job(
            db,
            job,
            status="success",
            total_input=loaded + errors,
            total_output=loaded,
            error_count=errors,
            quality_report=quality_report,
            message=message,
        )
        _write_operation_log(
            db,
            user=operator,
            module="etl",
            action="run",
            target="etl_pipeline",
            detail=message,
        )
        return job
    except Exception as exc:
        db.rollback()
        logger.exception("ETL执行失败: %s", exc)
        _finish_job(
            db,
            job,
            status="failed",
            total_input=0,
            total_output=0,
            error_count=1,
            quality_report={"warnings": [str(exc)]},
            message=f"ETL失败：{exc}",
        )
        _write_operation_log(
            db,
            user=operator,
            module="etl",
            action="run_failed",
            target="etl_pipeline",
            detail=str(exc),
        )
        raise


def list_jobs(db: Session, limit: int = 20) -> list[EtlJobRun]:
    query = select(EtlJobRun).order_by(EtlJobRun.started_at.desc()).limit(limit)
    return list(db.scalars(query).all())


def latest_quality_report(db: Session) -> dict:
    job = db.scalar(select(EtlJobRun).order_by(EtlJobRun.started_at.desc()))
    if not job:
        return {"warnings": ["暂无任务记录"]}
    return {
        "job_name": job.job_name,
        "status": job.status,
        "started_at": job.started_at,
        "finished_at": job.finished_at,
        "quality_report": job.quality_report,
        "message": job.message,
    }

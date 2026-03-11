from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import User
from app.schemas.dashboard import (
    DistributionItem,
    FunnelResponse,
    OrderItem,
    OverviewResponse,
    TrendItem,
)
from app.services.dashboard_service import (
    get_category_distribution,
    get_funnel,
    get_overview,
    get_platform_distribution,
    get_recent_orders,
    get_trend,
)

router = APIRouter(prefix="/api/dashboard", tags=["看板"])


@router.get("/overview", response_model=OverviewResponse)
def overview(
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = Query(default="all"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> OverviewResponse:
    return get_overview(db, start_date=start_date, end_date=end_date, platform=platform)


@router.get("/trend", response_model=list[TrendItem])
def trend(
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = Query(default="all"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[TrendItem]:
    return get_trend(db, start_date=start_date, end_date=end_date, platform=platform)


@router.get("/category-distribution", response_model=list[DistributionItem])
def category_distribution(
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = Query(default="all"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[DistributionItem]:
    return get_category_distribution(db, start_date=start_date, end_date=end_date, platform=platform)


@router.get("/platform-distribution", response_model=list[DistributionItem])
def platform_distribution(
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = Query(default="all"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[DistributionItem]:
    return get_platform_distribution(db, start_date=start_date, end_date=end_date, platform=platform)


@router.get("/funnel", response_model=FunnelResponse)
def funnel(
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = Query(default="all"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> FunnelResponse:
    return get_funnel(db, start_date=start_date, end_date=end_date, platform=platform)


@router.get("/orders", response_model=list[OrderItem])
def orders(
    limit: int = Query(default=20, ge=5, le=100),
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = Query(default="all"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[OrderItem]:
    return get_recent_orders(
        db,
        limit=limit,
        start_date=start_date,
        end_date=end_date,
        platform=platform,
    )

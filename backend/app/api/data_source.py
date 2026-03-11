from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models import DataSource, User
from app.schemas.data_source import DataSourceCreate, DataSourceResponse

router = APIRouter(prefix="/api/data-sources", tags=["数据源管理"])


@router.get("", response_model=list[DataSourceResponse])
def list_data_sources(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[DataSource]:
    query = select(DataSource).order_by(DataSource.created_at.desc())
    return list(db.scalars(query).all())


@router.post("", response_model=DataSourceResponse, status_code=status.HTTP_201_CREATED)
def create_data_source(
    payload: DataSourceCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin", "ops"])),
) -> DataSource:
    data_source = DataSource(**payload.model_dump())
    db.add(data_source)
    db.commit()
    db.refresh(data_source)
    return data_source


@router.delete("/{data_source_id}")
def delete_data_source(
    data_source_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(["admin", "ops"])),
) -> dict[str, str]:
    data_source = db.get(DataSource, data_source_id)
    if not data_source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据源不存在")

    db.delete(data_source)
    db.commit()
    return {"message": "删除成功"}

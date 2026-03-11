from datetime import datetime

from pydantic import BaseModel, Field


class DataSourceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    platform: str = Field(min_length=2, max_length=20)
    endpoint: str = Field(min_length=5, max_length=255)
    schedule_cron: str = Field(min_length=3, max_length=60)
    status: str = Field(default="active")
    remark: str | None = Field(default=None, max_length=500)


class DataSourceResponse(BaseModel):
    id: int
    name: str
    platform: str
    endpoint: str
    schedule_cron: str
    status: str
    remark: str | None
    created_at: datetime

    class Config:
        from_attributes = True

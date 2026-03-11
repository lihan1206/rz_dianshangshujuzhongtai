from datetime import datetime

from pydantic import BaseModel


class EtlJobResponse(BaseModel):
    id: int
    job_name: str
    mode: str
    status: str
    started_at: datetime
    finished_at: datetime | None
    total_input: int
    total_output: int
    error_count: int
    quality_report: dict
    message: str | None

    class Config:
        from_attributes = True


class EtlRunRequest(BaseModel):
    mode: str = "full"


class QualityReportResponse(BaseModel):
    job_name: str | None = None
    status: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    quality_report: dict
    message: str | None = None

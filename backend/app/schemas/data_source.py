import re
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

CRON_PATTERN = re.compile(
    r"^(\*|([0-9]|[1-5][0-9])(-([0-9]|[1-5][0-9]))?(,([0-9]|[1-5][0-9])(-([0-9]|[1-5][0-9]))?)*|\*\/([0-9]|[1-5][0-9]))\s+"
    r"(\*|([0-9]|1[0-9]|2[0-3])(-([0-9]|1[0-9]|2[0-3]))?(,([0-9]|1[0-9]|2[0-3])(-([0-9]|1[0-9]|2[0-3]))?)*|\*\/([0-9]|1[0-9]|2[0-3]))\s+"
    r"(\*|([1-9]|[12][0-9]|3[01])(-([1-9]|[12][0-9]|3[01]))?(,([1-9]|[12][0-9]|3[01])(-([1-9]|[12][0-9]|3[01]))?)*|\*\/([1-9]|[12][0-9]|3[01]))\s+"
    r"(\*|([1-9]|1[0-2])(-([1-9]|1[0-2]))?(,([1-9]|1[0-2])(-([1-9]|1[0-2]))?)*|\*\/([1-9]|1[0-2]))\s+"
    r"(\*|([0-6])(-([0-6]))?(,([0-6])(-([0-6]))?)*|\*\/([0-6]))$"
)

VALID_PLATFORMS = {"taobao", "jd", "pinduoduo", "self"}
VALID_STATUSES = {"active", "paused"}


class DataSourceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50, description="任务名称")
    platform: str = Field(min_length=2, max_length=20, description="平台")
    endpoint: str = Field(min_length=5, max_length=255, description="接口地址")
    schedule_cron: str = Field(min_length=9, max_length=60, description="调度表达式")
    status: str = Field(default="active", description="任务状态")
    remark: str | None = Field(default=None, max_length=200, description="备注")

    @field_validator("platform")
    @classmethod
    def validate_platform(cls, v: str) -> str:
        if v not in VALID_PLATFORMS:
            raise ValueError(f"无效的平台，可选值: {', '.join(VALID_PLATFORMS)}")
        return v

    @field_validator("endpoint")
    @classmethod
    def validate_endpoint(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError("接口地址必须以 http:// 或 https:// 开头")
        return v

    @field_validator("schedule_cron")
    @classmethod
    def validate_cron(cls, v: str) -> str:
        if not CRON_PATTERN.match(v):
            raise ValueError("无效的Cron表达式，格式: 分 时 日 月 周，例如: 0 */2 * * *")
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in VALID_STATUSES:
            raise ValueError(f"无效的状态，可选值: {', '.join(VALID_STATUSES)}")
        return v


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

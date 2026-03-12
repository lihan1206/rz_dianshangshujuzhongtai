import re
from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class DataSourceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    platform: str = Field(min_length=2, max_length=20)
    endpoint: str = Field(min_length=5, max_length=255)
    schedule_cron: str = Field(min_length=3, max_length=60)
    status: str = Field(default="active")
    remark: str | None = Field(default=None, max_length=500)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("任务名称不能为空")
        if len(v) < 2:
            raise ValueError("任务名称至少2个字符")
        if len(v) > 120:
            raise ValueError("任务名称最多120个字符")
        return v

    @field_validator("platform")
    @classmethod
    def validate_platform(cls, v: str) -> str:
        allowed_platforms = {"taobao", "jd", "pinduoduo", "self"}
        if v not in allowed_platforms:
            raise ValueError(f"平台必须是以下之一: {', '.join(allowed_platforms)}")
        return v

    @field_validator("endpoint")
    @classmethod
    def validate_endpoint(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("接口地址不能为空")
        # 支持 http/https URL 或 internal:// 协议
        url_pattern = re.compile(
            r"^(https?://.+|internal://[a-zA-Z_][a-zA-Z0-9_]*(?:\?.*)?)$"
        )
        if not url_pattern.match(v):
            raise ValueError("接口地址格式不正确，必须是有效的URL或以 internal:// 开头的内部地址")
        return v

    @field_validator("schedule_cron")
    @classmethod
    def validate_cron(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("调度表达式不能为空")
        # 支持标准 cron 格式: 分 时 日 月 周
        # 也支持 @hourly, @daily, @weekly 等简写
        cron_pattern = re.compile(
            r"^(@(yearly|monthly|weekly|daily|hourly|reboot)|"
            r"(@every \d+[smhd])|"
            r"((((\d+,)*\d+|(\d+\/\d+)|\*|\?)\s?){5,7}))$"
        )
        if not cron_pattern.match(v):
            raise ValueError("调度表达式格式不正确，请使用标准 cron 格式或简写如 @hourly")
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        allowed_statuses = {"active", "paused"}
        if v not in allowed_statuses:
            raise ValueError(f"状态必须是以下之一: {', '.join(allowed_statuses)}")
        return v

    @field_validator("remark")
    @classmethod
    def validate_remark(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.strip()
            if len(v) > 500:
                raise ValueError("备注最多500个字符")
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

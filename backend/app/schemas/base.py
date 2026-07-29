"""
基础 Schema
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    """基础 Schema 类"""

    model_config = ConfigDict(
        from_attributes=True,  # 允许从 ORM 对象创建
        populate_by_name=True,
    )


class TimestampMixin(BaseSchema):
    """时间戳混入类"""

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ResponseBase(BaseSchema):
    """基础响应类"""

    code: int = 200
    message: str = "success"
    data: Optional[Any] = None

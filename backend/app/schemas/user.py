"""
用户相关 Schema
"""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema, TimestampMixin
from pydantic import EmailStr, Field


class UserBase(BaseSchema):
    """用户基础 Schema"""

    email: EmailStr
    nickname: str = ""


class UserCreate(UserBase):
    """创建用户 Schema"""

    password: str = Field(..., min_length=6, max_length=50)


class UserResponse(UserBase, TimestampMixin):
    """用户响应 Schema"""

    id: int
    is_active: bool
    email_verified: bool
    last_login_at: Optional[datetime] = None


class UserUpdate(BaseSchema):
    """更新用户 Schema"""

    nickname: Optional[str] = None


class UserEmailSettings(BaseSchema):
    """用户邮箱设置 Schema"""

    email: EmailStr
    email_enabled: bool = True
    push_time: str = "09:30"


class TokenResponse(BaseSchema):
    """Token响应 Schema"""

    access_token: str
    token_type: str
    expires_in: int


class PasswordResetRequest(BaseSchema):
    """密码重置请求 Schema"""

    email: EmailStr


class PasswordResetConfirm(BaseSchema):
    """密码重置确认 Schema"""

    token: str
    new_password: str = Field(..., min_length=6, max_length=50)

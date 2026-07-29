"""
用户相关模型
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from app.models.base import Base
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.subscription import Subscription


class User(Base):
    """用户表"""

    __tablename__ = "users"
    __table_args__ = {"comment": "用户表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="用户ID")
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True, comment="邮箱"
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False, comment="密码哈希")
    nickname: Mapped[str] = mapped_column(String(50), default="", comment="昵称")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否激活")
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否管理员")
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False, comment="邮箱是否验证")
    last_login_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="最后登录时间"
    )

    # 关联关系
    subscriptions: Mapped[list["Subscription"]] = relationship(
        "Subscription", back_populates="user", cascade="all, delete-orphan"
    )
    email_settings: Mapped[Optional["UserEmailSetting"]] = relationship(
        "UserEmailSetting", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )


class UserEmailSetting(Base):
    """用户邮箱设置表"""

    __tablename__ = "user_email_settings"
    __table_args__ = {"comment": "用户邮箱设置表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID"
    )
    email: Mapped[str] = mapped_column(String(255), nullable=False, comment="接收邮件的邮箱地址")
    email_enabled: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用邮件推送")
    push_time: Mapped[str] = mapped_column(String(5), default="09:30", comment="推送时间 (HH:MM)")

    # 关联关系
    user: Mapped["User"] = relationship("User", back_populates="email_settings")

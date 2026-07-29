"""
邮件推送相关模型
"""

from datetime import datetime
from typing import Optional

from app.models.base import Base
from sqlalchemy import BigInteger, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column


class EmailPushRecord(Base):
    """邮件推送记录表"""

    __tablename__ = "email_push_records"
    __table_args__ = {"comment": "邮件推送记录表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True, comment="用户ID")
    email: Mapped[str] = mapped_column(String(255), nullable=False, comment="接收邮箱")
    push_type: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="推送类型: morning/evening"
    )
    stock_codes: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="推送的股票列表，逗号分隔")
    subject: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="邮件主题")
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="邮件内容（HTML）")
    status: Mapped[str] = mapped_column(
        String(20), default="pending", comment="状态: pending/sent/failed"
    )
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="错误信息")
    sent_at: Mapped[Optional[datetime]] = mapped_column(nullable=True, comment="发送时间")

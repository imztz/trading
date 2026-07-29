"""AI分析历史模型."""

from datetime import date, datetime
from typing import Any, Optional

from app.models.base import Base
from sqlalchemy import BigInteger, Date, DateTime, Float, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column


class AIAnalysisHistory(Base):
    """AI分析历史表."""

    __tablename__ = "ai_analysis_history"
    __table_args__ = {"comment": "AI分析历史表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(String(10), nullable=False, index=True, comment="股票代码")
    analysis_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="分析日期")
    final_rating: Mapped[str] = mapped_column(String(20), nullable=False, comment="最终评级")
    entry_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True, comment="建议入场价")
    stop_loss: Mapped[Optional[float]] = mapped_column(Float, nullable=True, comment="止损价")
    target_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True, comment="目标价")
    time_horizon: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="时间范围")
    full_report: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONB, nullable=True, comment="完整报告树"
    )
    actual_return: Mapped[Optional[float]] = mapped_column(Float, nullable=True, comment="实际收益率 %")
    reflection: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="反思总结")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False, comment="创建时间"
    )
    reflected_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True, comment="反思时间"
    )

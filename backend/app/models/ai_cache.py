"""
AI分析缓存模型
"""

from datetime import date
from typing import Any, Optional

from app.models.base import Base
from sqlalchemy import BigInteger, Date, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column


class AIAnalysisCache(Base):
    """AI分析缓存表"""

    __tablename__ = "ai_analysis_cache"
    __table_args__ = {"comment": "AI分析缓存表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(String(10), nullable=False, index=True, comment="股票代码")
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="交易日期")
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="技术面综述")
    suggestion: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="操作建议")
    risk_warning: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="风险提示")
    key_levels: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONB, nullable=True, comment="关键价位 {support: xx, resistance: xx}"
    )
    full_analysis: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="完整分析文本")
    model_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="模型版本")

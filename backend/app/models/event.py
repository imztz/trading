"""
事件催化数据模型
"""

from datetime import datetime
from decimal import Decimal as PyDecimal
from typing import Optional

from app.models.base import Base
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Numeric as Decimal


class Event(Base):
    """事件信息表"""

    __tablename__ = "events"
    __table_args__ = {"comment": "事件信息表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="事件唯一ID")
    event_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
        comment="事件类型: POLICY/GEOPOLITICAL/ECONOMIC/INDUSTRY/COMPANY",
    )

    # 事件内容
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="事件标题")
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="事件详细内容")
    summary: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="事件摘要")

    # 来源信息
    source: Mapped[str] = mapped_column(String(50), nullable=False, comment="来源")
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="来源链接")
    publish_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="发布时间")

    # 影响范围
    affected_sectors: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, comment="影响板块代码列表，逗号分隔"
    )
    affected_stocks: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, comment="影响股票代码列表，逗号分隔"
    )

    # 分析结果
    impact_level: Mapped[str] = mapped_column(
        String(10), nullable=False, default="MEDIUM", comment="影响级别: HIGH/MEDIUM/LOW"
    )
    sentiment: Mapped[str] = mapped_column(
        String(10), nullable=False, default="NEUTRAL", comment="情感倾向: POSITIVE/NEGATIVE/NEUTRAL"
    )
    expected_duration: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True, comment="预期持续时间"
    )
    catalyst_strength: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="催化剂强度0-100"
    )

    # 关联事件
    related_events: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, comment="相关事件ID列表，逗号分隔"
    )

    # 统计
    view_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="浏览次数")
    is_active: Mapped[bool] = mapped_column(default=True, comment="是否有效")


class EventStockImpact(Base):
    """事件对股票的影响记录"""

    __tablename__ = "event_stock_impacts"
    __table_args__ = {"comment": "事件对股票的影响记录"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("events.event_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="事件ID",
    )
    stock_code: Mapped[str] = mapped_column(
        String(10),
        ForeignKey("stocks.code", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="股票代码",
    )

    # 影响数据
    impact_score: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="影响评分-100到100"
    )
    price_change_1d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="1日涨跌幅%"
    )
    price_change_3d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="3日涨跌幅%"
    )
    price_change_5d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="5日涨跌幅%"
    )

    # 关联分析
    correlation_type: Mapped[str] = mapped_column(
        String(20), nullable=False, default="DIRECT", comment="关联类型: DIRECT/INDIRECT"
    )

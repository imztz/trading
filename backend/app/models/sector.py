"""
板块数据模型
"""

from datetime import date
from decimal import Decimal as PyDecimal
from typing import Optional

from app.models.base import Base
from sqlalchemy import BigInteger, Date, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Numeric as Decimal


class Sector(Base):
    """板块信息表"""

    __tablename__ = "sectors"
    __table_args__ = {"comment": "板块信息表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    sector_code: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False, index=True, comment="板块代码"
    )
    sector_name: Mapped[str] = mapped_column(String(50), nullable=False, comment="板块名称")
    sector_type: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="板块类型: industry/concept/region"
    )
    parent_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="父板块代码")
    component_stocks: Mapped[Optional[str]] = mapped_column(
        String(2000), nullable=True, comment="成分股代码列表，逗号分隔"
    )
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="板块描述")


class SectorDaily(Base):
    """板块日线数据表"""

    __tablename__ = "sector_daily"
    __table_args__ = (
        UniqueConstraint("sector_code", "trade_date", name="uix_sector_daily_code_date"),
        {"comment": "板块日线数据表"},
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    sector_code: Mapped[str] = mapped_column(String(20), nullable=False, index=True, comment="板块代码")
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="交易日期")

    # 价格数据
    open_price: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="开盘价"
    )
    high_price: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="最高价"
    )
    low_price: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="最低价"
    )
    close_price: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="收盘价"
    )
    change_percent: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="涨跌幅%"
    )

    # 成交数据
    volume: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="成交量（万手）"
    )
    amount: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="成交额（亿元）"
    )
    turnover_rate: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="换手率%"
    )
    volume_ratio: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="量比"
    )

    # 板块内个股统计
    up_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="上涨家数")
    down_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="下跌家数")
    limit_up_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="涨停家数")
    limit_down_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="跌停家数")

    # 热度指标
    heat_score: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="热度评分0-100"
    )
    consecutive_up_days: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="连续上涨天数"
    )


class SectorFlow(Base):
    """板块资金流向表"""

    __tablename__ = "sector_flows"
    __table_args__ = (
        UniqueConstraint("sector_code", "trade_date", name="uix_sector_flow_code_date"),
        {"comment": "板块资金流向表"},
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    sector_code: Mapped[str] = mapped_column(String(20), nullable=False, index=True, comment="板块代码")
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="交易日期")

    # 当日资金流向
    net_inflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="净流入（亿元）"
    )
    main_net: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="主力净流入（亿元）"
    )

    # 累计资金流向
    net_1d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="1日净流入"
    )
    net_3d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="3日净流入"
    )
    net_5d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="5日净流入"
    )
    net_10d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="10日净流入"
    )
    net_20d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="20日净流入"
    )

    # 资金持续流入天数
    consecutive_inflow_days: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="资金持续流入天数"
    )

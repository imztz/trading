"""
股票相关模型
"""

from datetime import date
from decimal import Decimal as PyDecimal
from typing import TYPE_CHECKING, Optional

from app.models.base import Base
from sqlalchemy import BigInteger, Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Numeric as Decimal

if TYPE_CHECKING:
    from app.models.stock_fundamental import StockFundamental
    from app.models.subscription import Subscription


class Stock(Base):
    """股票基础信息表"""

    __tablename__ = "stocks"
    __table_args__ = {"comment": "股票基础信息表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(
        String(10), unique=True, nullable=False, index=True, comment="股票代码，如 600519"
    )
    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="股票名称")
    full_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="全名")
    industry: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True, index=True, comment="所属行业"
    )
    sector: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="所属板块")
    listing_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, comment="上市日期")
    is_active: Mapped[bool] = mapped_column(default=True, comment="是否可交易")

    # 关联关系
    subscriptions: Mapped[list["Subscription"]] = relationship(
        "Subscription", back_populates="stock"
    )
    daily_data: Mapped[list["StockDailyData"]] = relationship(
        "StockDailyData", back_populates="stock", cascade="all, delete-orphan"
    )
    indicators: Mapped[list["StockIndicator"]] = relationship(
        "StockIndicator", back_populates="stock", cascade="all, delete-orphan"
    )
    fundamentals: Mapped[list["StockFundamental"]] = relationship(
        "StockFundamental", back_populates="stock", cascade="all, delete-orphan"
    )


class StockDailyData(Base):
    """股票日K数据表"""

    __tablename__ = "stock_daily_data"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(
        ForeignKey("stocks.code", ondelete="CASCADE"), nullable=False, index=True, comment="股票代码"
    )
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="交易日期")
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
    volume: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="成交量（股）")
    amount: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="成交额（元）"
    )
    amplitude: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="振幅 %"
    )
    change_percent: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="涨跌幅 %"
    )
    change_amount: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="涨跌额"
    )
    turnover_rate: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="换手率 %"
    )

    # 关联关系
    stock: Mapped[Stock] = relationship("Stock", back_populates="daily_data")

    __table_args__ = (
        {"comment": "股票日K数据表"},
        # 唯一约束：每只股票每天只有一条记录
        # UniqueConstraint("stock_code", "trade_date", name="uix_daily_code_date"),
    )


class StockIndicator(Base):
    """技术指标表"""

    __tablename__ = "stock_indicators"
    __table_args__ = {"comment": "技术指标表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(
        ForeignKey("stocks.code", ondelete="CASCADE"), nullable=False, index=True, comment="股票代码"
    )
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="交易日期")

    # MA 移动平均线
    ma5: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="MA5"
    )
    ma10: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="MA10"
    )
    ma20: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="MA20"
    )
    ma60: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="MA60"
    )

    # MACD
    macd_dif: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="MACD DIF"
    )
    macd_dea: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="MACD DEA"
    )
    macd_bar: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 4), nullable=True, comment="MACD 柱状图"
    )
    macd_signal: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True, comment="MACD信号: golden_cross/death_cross/neutral"
    )

    # KDJ
    kdj_k: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="KDJ K值"
    )
    kdj_d: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="KDJ D值"
    )
    kdj_j: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="KDJ J值"
    )
    kdj_signal: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="KDJ信号")

    # RSI
    rsi6: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="RSI6"
    )
    rsi12: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="RSI12"
    )
    rsi24: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 2), nullable=True, comment="RSI24"
    )
    rsi_signal: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="RSI信号")

    # BOLL 布林带
    boll_up: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="布林带上轨"
    )
    boll_mid: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="布林带中轨"
    )
    boll_low: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="布林带下轨"
    )
    boll_position: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True, comment="布林带位置: upper/middle/lower"
    )

    # 关联关系
    stock: Mapped[Stock] = relationship("Stock", back_populates="indicators")

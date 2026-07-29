"""股票基本面数据模型."""

from datetime import date
from decimal import Decimal as PyDecimal
from typing import TYPE_CHECKING, Any, Optional

from app.models.base import Base
from sqlalchemy import BigInteger, Date, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Numeric as Decimal

if TYPE_CHECKING:
    from app.models.stock import Stock


class StockFundamental(Base):
    """股票基本面数据表."""

    __tablename__ = "stock_fundamentals"
    __table_args__ = {"comment": "股票基本面数据表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(
        ForeignKey("stocks.code", ondelete="CASCADE"), nullable=False, index=True, comment="股票代码"
    )
    report_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="报告日期")
    pe_ttm: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="市盈率TTM"
    )
    pb: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="市净率"
    )
    roe: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="净资产收益率 %"
    )
    gross_margin: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="毛利率 %"
    )
    net_margin: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="净利率 %"
    )
    revenue_growth: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="营收增长率 %"
    )
    profit_growth: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="净利润增长率 %"
    )
    debt_ratio: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](10, 2), nullable=True, comment="资产负债率 %"
    )
    score: Mapped[Optional[int]] = mapped_column(nullable=True, comment="基本面评分 0-100")
    risk_flags: Mapped[Optional[list[Any]]] = mapped_column(JSONB, default=None, comment="风险标志列表")

    stock: Mapped["Stock"] = relationship("Stock", back_populates="fundamentals")

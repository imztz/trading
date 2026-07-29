"""
资金流向数据模型
"""

from datetime import date
from decimal import Decimal as PyDecimal
from typing import Optional

from app.models.base import Base
from sqlalchemy import BigInteger, Date, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Numeric as Decimal


class CapitalFlow(Base):
    """个股资金流向表"""

    __tablename__ = "capital_flows"
    __table_args__ = (
        UniqueConstraint("stock_code", "trade_date", name="uix_capital_flow_code_date"),
        {"comment": "个股资金流向表"},
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(
        ForeignKey("stocks.code", ondelete="CASCADE"), nullable=False, index=True, comment="股票代码"
    )
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="交易日期")

    # 主力资金
    main_inflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="主力流入（元）"
    )
    main_outflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="主力流出（元）"
    )
    main_net: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="主力净流入（元）"
    )

    # 散户资金
    retail_inflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="散户流入（元）"
    )
    retail_outflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="散户流出（元）"
    )
    retail_net: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="散户净流入（元）"
    )

    # 大单（>100万）
    large_inflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="大单流入（元）"
    )
    large_outflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="大单流出（元）"
    )
    large_net: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="大单净流入（元）"
    )
    large_order_count: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="大单成交笔数"
    )

    # 中单（20-100万）
    medium_inflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="中单流入（元）"
    )
    medium_outflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="中单流出（元）"
    )
    medium_net: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="中单净流入（元）"
    )
    medium_order_count: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="中单成交笔数"
    )

    # 小单（<20万）
    small_inflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="小单流入（元）"
    )
    small_outflow: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="小单流出（元）"
    )
    small_net: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](15, 2), nullable=True, comment="小单净流入（元）"
    )
    small_order_count: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="小单成交笔数"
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

    # 资金强度
    intensity: Mapped[Optional[PyDecimal]] = mapped_column(
        Decimal[PyDecimal](5, 4), nullable=True, comment="资金强度 = 净流入 / 成交额"
    )

    # 关联关系在查询时通过stock_code关联，不使用relationship避免循环导入


def calculate_intensity(
    net_amount: Optional[PyDecimal], turnover: Optional[PyDecimal]
) -> Optional[PyDecimal]:
    """计算资金强度"""
    if net_amount is None or turnover is None or turnover == 0:
        return None
    result = float(net_amount) / float(turnover)
    return PyDecimal(result).quantize(PyDecimal("0.0001"))

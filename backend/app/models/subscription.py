"""
订阅相关模型
"""

from typing import TYPE_CHECKING

from app.models.base import Base
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.stock import Stock
    from app.models.user import User


class Subscription(Base):
    """股票订阅表"""

    __tablename__ = "subscriptions"
    __table_args__ = {"comment": "股票订阅表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False, index=True, comment="用户ID"
    )
    stock_code: Mapped[str] = mapped_column(
        String(10), ForeignKey("stocks.code"), nullable=False, index=True, comment="股票代码"
    )
    push_enabled: Mapped[bool] = mapped_column(default=True, comment="是否启用推送")
    push_time: Mapped[str] = mapped_column(String(5), default="09:30", comment="推送时间 (HH:MM)")

    # 关联关系
    user: Mapped["User"] = relationship("User", back_populates="subscriptions")
    stock: Mapped["Stock"] = relationship("Stock", back_populates="subscriptions")

    def __repr__(self) -> str:
        return f"<Subscription(user_id={self.user_id}, stock_code='{self.stock_code}')>"

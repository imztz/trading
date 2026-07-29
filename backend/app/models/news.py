"""
新闻相关模型
"""

from datetime import datetime
from typing import Optional

from app.models.base import Base
from sqlalchemy import BigInteger, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column


class StockNews(Base):
    """股票新闻表"""

    __tablename__ = "stock_news"
    __table_args__ = {"comment": "股票新闻表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    stock_code: Mapped[str] = mapped_column(String(10), nullable=False, index=True, comment="股票代码")
    title: Mapped[str] = mapped_column(String(500), nullable=False, comment="新闻标题")
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="新闻内容")
    source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="新闻来源")
    url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="原文链接")
    publish_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True, comment="发布时间"
    )
    news_type: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True, comment="类型: news/announcement/research"
    )
    sentiment: Mapped[Optional[str]] = mapped_column(
        String(10), nullable=True, comment="情感: positive/negative/neutral"
    )

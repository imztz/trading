"""
数据模型模块
"""

from app.models.ai_analysis_history import AIAnalysisHistory
from app.models.ai_cache import AIAnalysisCache
from app.models.base import Base
from app.models.capital_flow import CapitalFlow
from app.models.email import EmailPushRecord
from app.models.event import Event, EventStockImpact
from app.models.news import StockNews
from app.models.sector import Sector, SectorDaily, SectorFlow
from app.models.stock import Stock, StockDailyData, StockIndicator
from app.models.stock_fundamental import StockFundamental
from app.models.strategy import BacktestResult, BacktestTrade, Strategy
from app.models.subscription import Subscription
from app.models.user import User, UserEmailSetting

__all__ = [
    "Base",
    "User",
    "UserEmailSetting",
    "Stock",
    "StockDailyData",
    "StockIndicator",
    "StockFundamental",
    "Subscription",
    "EmailPushRecord",
    "StockNews",
    "AIAnalysisCache",
    "AIAnalysisHistory",
    "CapitalFlow",
    "Sector",
    "SectorDaily",
    "SectorFlow",
    "Event",
    "EventStockImpact",
    "Strategy",
    "BacktestResult",
    "BacktestTrade",
]

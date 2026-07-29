"""
API V1 路由
"""

from app.api.v1 import (
    analysis,
    auth,
    backtest,
    capital_flow,
    event,
    sector,
    stocks,
    subscriptions,
    users,
    volume_price,
)
from fastapi import APIRouter

router = APIRouter()

# 注册各模块路由
router.include_router(stocks.router, prefix="/stocks", tags=["股票"])
router.include_router(analysis.router, prefix="/analysis", tags=["分析"])
router.include_router(subscriptions.router, prefix="/subscriptions", tags=["订阅"])
router.include_router(users.router, prefix="/users", tags=["用户"])
router.include_router(auth.router, prefix="/auth", tags=["认证"])

# 深度分析模块
router.include_router(capital_flow.router, prefix="/capital-flow", tags=["资金流向"])
router.include_router(sector.router, prefix="/sectors", tags=["板块分析"])
router.include_router(event.router, prefix="/events", tags=["事件催化"])
router.include_router(volume_price.router, prefix="/volume-price", tags=["量价配合"])
router.include_router(backtest.router, prefix="/backtest", tags=["策略回测"])

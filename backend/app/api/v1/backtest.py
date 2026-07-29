"""
策略回测 API
"""

from decimal import Decimal
from typing import Any, Optional

from app.api.v1.auth import get_current_user
from app.core.analysis.backtest import BacktestEngine
from app.core.analysis.backtest.strategies import (
    BreakoutStrategy,
    CapitalFlowStrategy,
    MACrossStrategy,
)
from app.db.connection import get_db
from app.models.strategy import Strategy
from app.models.user import User
from app.schemas.backtest import BacktestRunRequest, StrategyCreateRequest, StrategyResponse
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()

STRATEGY_MAP = {
    "ma_cross": MACrossStrategy,
    "breakout": BreakoutStrategy,
    "capital_flow": CapitalFlowStrategy,
}


@router.post("/strategies", response_model=StrategyResponse)
async def create_strategy(
    request: StrategyCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StrategyResponse:
    """创建策略"""
    strategy = Strategy(
        user_id=current_user.id,
        name=request.name,
        description=request.description,
        strategy_type=request.strategy_type,
        parameters=request.parameters or {},
        stop_loss=request.stop_loss,
        take_profit=request.take_profit,
        max_position=request.max_position,
        initial_capital=request.initial_capital,
    )
    db.add(strategy)
    await db.commit()
    await db.refresh(strategy)
    return StrategyResponse(
        id=strategy.id,
        name=strategy.name,
        description=strategy.description,
        strategy_type=strategy.strategy_type,
        parameters=strategy.parameters,
        stop_loss=Decimal(str(strategy.stop_loss)) if strategy.stop_loss is not None else None,
        take_profit=Decimal(str(strategy.take_profit))
        if strategy.take_profit is not None
        else None,
        max_position=Decimal(str(strategy.max_position))
        if strategy.max_position is not None
        else None,
        initial_capital=Decimal(str(strategy.initial_capital)),
        is_active=strategy.is_active,
    )


@router.get("/strategies", response_model=list[StrategyResponse])
async def get_strategies(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[StrategyResponse]:
    """获取策略列表"""
    result = await db.execute(select(Strategy).where(Strategy.user_id == current_user.id))
    strategies = list(result.scalars().all())
    return [
        StrategyResponse(
            id=s.id,
            name=s.name,
            description=s.description,
            strategy_type=s.strategy_type,
            parameters=s.parameters,
            stop_loss=Decimal(str(s.stop_loss)) if s.stop_loss is not None else None,
            take_profit=Decimal(str(s.take_profit)) if s.take_profit is not None else None,
            max_position=Decimal(str(s.max_position)) if s.max_position is not None else None,
            initial_capital=Decimal(str(s.initial_capital)),
            is_active=s.is_active,
        )
        for s in strategies
    ]


@router.post("/run")
async def run_backtest(
    request: BacktestRunRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """运行回测"""
    # 获取策略
    result = await db.execute(
        select(Strategy).where(
            Strategy.id == request.strategy_id, Strategy.user_id == current_user.id
        )
    )
    strategy_model: Optional[Strategy] = result.scalar_one_or_none()

    if not strategy_model:
        raise HTTPException(status_code=404, detail="策略不存在")

    # 获取策略类
    strategy_class = STRATEGY_MAP.get(strategy_model.strategy_type)
    if not strategy_class:
        raise HTTPException(status_code=400, detail="不支持的策略类型")

    # 创建策略实例
    strategy = strategy_class(strategy_model.parameters)  # type: ignore[abstract]

    # 运行回测
    engine = BacktestEngine(db)
    backtest_result = await engine.run_backtest(
        strategy,
        request.stock_codes,
        request.start_date,
        request.end_date,
    )

    return {
        "total_return": float(backtest_result.total_return),
        "annualized_return": float(backtest_result.annualized_return),
        "max_drawdown": float(backtest_result.max_drawdown),
        "sharpe_ratio": float(backtest_result.sharpe_ratio)
        if backtest_result.sharpe_ratio
        else None,
        "win_rate": float(backtest_result.win_rate),
        "total_trades": backtest_result.total_trades,
        "winning_trades": backtest_result.winning_trades,
        "losing_trades": backtest_result.losing_trades,
        "equity_curve": backtest_result.equity_curve,
    }

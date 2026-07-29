"""
技术分析 API
"""

from typing import Any, Optional

from app.core.ai.orchestrator import MultiAgentOrchestrator
from app.db.connection import get_db
from app.schemas.analysis import (
    AIAnalysisResponse,
    FullReportResponse,
    IndicatorResponse,
    MultiAgentAnalysisResponse,
    TrendAnalysisResponse,
)
from app.services.analysis_service import AnalysisService
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("/{code}/indicators", response_model=IndicatorResponse)
async def get_indicators(
    code: str,
    indicators: Optional[str] = Query(None, description="指标列表，逗号分隔"),
    db: AsyncSession = Depends(get_db),
) -> IndicatorResponse:
    """
    获取股票技术指标
    """
    service = AnalysisService(db)
    data = await service.get_indicators(code)
    if not data:
        raise HTTPException(status_code=404, detail="股票不存在或暂无数据")
    return data


@router.get("/{code}/trend", response_model=TrendAnalysisResponse)
async def get_trend(
    code: str,
    db: AsyncSession = Depends(get_db),
) -> TrendAnalysisResponse:
    """
    获取股票趋势分析
    """
    service = AnalysisService(db)
    data = await service.get_trend_analysis(code)
    if not data:
        raise HTTPException(status_code=404, detail="股票不存在或暂无数据")
    return data


@router.get("/{code}/ai-summary", response_model=AIAnalysisResponse)
async def get_ai_summary(
    code: str,
    force_refresh: bool = Query(False, description="强制刷新缓存"),
    db: AsyncSession = Depends(get_db),
) -> AIAnalysisResponse:
    """
    获取AI分析说明
    """
    service = AnalysisService(db)
    data = await service.get_ai_analysis(code, force_refresh=force_refresh)
    if not data:
        raise HTTPException(status_code=404, detail="股票不存在或暂无数据")
    return data


@router.get("/{code}/report", response_model=FullReportResponse)
async def get_full_report(
    code: str,
    db: AsyncSession = Depends(get_db),
) -> FullReportResponse:
    """
    获取综合分析报告
    """
    service = AnalysisService(db)
    data = await service.get_full_report(code)
    if not data:
        raise HTTPException(status_code=404, detail="股票不存在或暂无数据")
    return data


@router.get("/{code}/full", response_model=MultiAgentAnalysisResponse)
async def get_multi_agent_analysis(
    code: str,
    db: AsyncSession = Depends(get_db),
) -> MultiAgentAnalysisResponse:
    """
    获取多智能体完整分析报告
    """
    orchestrator = MultiAgentOrchestrator(db)
    state = await orchestrator.run_full_analysis(code)

    if state.status == "failed":
        raise HTTPException(status_code=404, detail="股票不存在或分析失败")

    return MultiAgentAnalysisResponse(
        code=state.stock_code,
        name=state.stock_name,
        current_price=state.current_price,
        change_percent=state.change_percent,
        status=state.status,
        current_step=state.current_step,
        errors=state.errors,
        technical_report=state.technical_report.model_dump() if state.technical_report else None,
        fundamental_report=state.fundamental_report,
        sentiment_report=state.sentiment_report,
        news_report=state.news_report,
        bull_case=state.bull_case,
        bear_case=state.bear_case,
        research_plan=state.research_plan.model_dump() if state.research_plan else None,
        risk_assessment=state.risk_assessment.model_dump() if state.risk_assessment else None,
        trader_proposal=state.trader_proposal,
        portfolio_decision=state.portfolio_decision.model_dump()
        if state.portfolio_decision
        else None,
    )


@router.get("/{code}/status", response_model=dict)
async def get_analysis_status(
    code: str,
) -> dict[str, Any]:
    """
    获取分析状态
    """
    return {
        "code": code,
        "status": "idle",
        "current_step": "",
        "message": "分析任务同步执行，调用 /full 接口即可获取完整结果",
    }

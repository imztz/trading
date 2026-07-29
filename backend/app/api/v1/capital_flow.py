"""
资金流向 API
"""

from app.core.analysis.capital_flow import CapitalFlowAnalyzer
from app.db.connection import get_db
from app.schemas.capital_flow import (
    SectorFlowAnalysisResponse,
    SectorFlowRankingResponse,
    StockFlowAnalysisResponse,
)
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("/stock/{stock_code}", response_model=StockFlowAnalysisResponse)
async def get_stock_capital_flow(
    stock_code: str,
    days: int = 20,
    db: AsyncSession = Depends(get_db),
) -> StockFlowAnalysisResponse:
    """获取个股资金流向分析"""
    analyzer = CapitalFlowAnalyzer(db)
    result = await analyzer.analyze_stock_flow(stock_code, days)
    return StockFlowAnalysisResponse(**result)


@router.get("/sector/ranking", response_model=list[SectorFlowRankingResponse])
async def get_sector_flow_ranking(
    sector_type: str = "industry",
    top_n: int = 20,
    db: AsyncSession = Depends(get_db),
) -> list[SectorFlowRankingResponse]:
    """获取板块资金流向排名"""
    analyzer = CapitalFlowAnalyzer(db)
    result = await analyzer.get_sector_flow_ranking(sector_type, top_n)
    return [SectorFlowRankingResponse(**item) for item in result]


@router.get("/sector/{sector_code}", response_model=SectorFlowAnalysisResponse)
async def get_sector_capital_flow(
    sector_code: str,
    period: str = "1m",
    db: AsyncSession = Depends(get_db),
) -> SectorFlowAnalysisResponse:
    """获取板块资金流向分析"""
    analyzer = CapitalFlowAnalyzer(db)
    result = await analyzer.analyze_sector_flow(sector_code, period)
    return SectorFlowAnalysisResponse(**result)

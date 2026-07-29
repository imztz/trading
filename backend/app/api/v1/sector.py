"""
板块分析 API
"""

from app.core.analysis.sector_heat import SectorHeatAnalyzer
from app.core.analysis.sector_resonance import SectorResonanceAnalyzer
from app.db.connection import get_db
from app.schemas.sector import (
    HotSectorResponse,
    IndustryChainResponse,
    SectorClusterResponse,
    SectorHeatResponse,
    SectorRankingResponse,
    SectorResonanceResponse,
    SectorRotationResponse,
)
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("/heat/{sector_code}", response_model=SectorHeatResponse)
async def get_sector_heat(
    sector_code: str,
    db: AsyncSession = Depends(get_db),
) -> SectorHeatResponse:
    """获取板块热度"""
    analyzer = SectorHeatAnalyzer(db)
    result = await analyzer.calculate_heat_score(sector_code)
    return SectorHeatResponse(**result)


@router.get("/rotation", response_model=SectorRotationResponse)
async def get_sector_rotation(
    db: AsyncSession = Depends(get_db),
) -> SectorRotationResponse:
    """获取板块轮动情况"""
    analyzer = SectorHeatAnalyzer(db)
    result = await analyzer.detect_sector_rotation()
    return SectorRotationResponse(**result)


@router.get("/hot", response_model=list[HotSectorResponse])
async def get_hot_sectors(
    days: int = 5,
    top_n: int = 10,
    db: AsyncSession = Depends(get_db),
) -> list[HotSectorResponse]:
    """获取热点板块"""
    analyzer = SectorHeatAnalyzer(db)
    result = await analyzer.get_hot_sectors(days, top_n)
    return [HotSectorResponse(**item) for item in result]


@router.get("/ranking", response_model=list[SectorRankingResponse])
async def get_sector_ranking(
    sort_by: str = "change_percent",
    top_n: int = 20,
    db: AsyncSession = Depends(get_db),
) -> list[SectorRankingResponse]:
    """获取板块排名"""
    analyzer = SectorHeatAnalyzer(db)
    result = await analyzer.get_sector_ranking(sort_by, top_n)
    return [SectorRankingResponse(**item) for item in result]


@router.get("/resonance/{sector_code}", response_model=SectorResonanceResponse)
async def get_sector_resonance(
    sector_code: str,
    days: int = 5,
    db: AsyncSession = Depends(get_db),
) -> SectorResonanceResponse:
    """获取板块共振"""
    analyzer = SectorResonanceAnalyzer(db)
    result = await analyzer.detect_resonance(sector_code, days)
    return SectorResonanceResponse(**result)


@router.get("/chain/{industry}", response_model=IndustryChainResponse)
async def get_industry_chain(
    industry: str,
    db: AsyncSession = Depends(get_db),
) -> IndustryChainResponse:
    """获取产业链联动"""
    analyzer = SectorResonanceAnalyzer(db)
    result = await analyzer.analyze_industry_chain(industry)
    return IndustryChainResponse(**result)


@router.get("/clusters", response_model=list[SectorClusterResponse])
async def get_sector_clusters(
    days: int = 3,
    db: AsyncSession = Depends(get_db),
) -> list[SectorClusterResponse]:
    """获取板块集群"""
    analyzer = SectorResonanceAnalyzer(db)
    result = await analyzer.detect_sector_clusters(days)
    return [SectorClusterResponse(**item) for item in result]

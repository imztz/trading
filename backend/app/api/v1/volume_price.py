"""
量价配合 API
"""

from app.core.analysis.volume_price import VolumePriceAnalyzer
from app.db.connection import get_db
from app.schemas.volume_price import (
    ChipDistributionResponse,
    DivergenceResponse,
    VolumePriceResponse,
)
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("/relationship/{stock_code}", response_model=VolumePriceResponse)
async def get_volume_price_relationship(
    stock_code: str,
    db: AsyncSession = Depends(get_db),
) -> VolumePriceResponse:
    """获取量价关系分析"""
    analyzer = VolumePriceAnalyzer(db)
    result = await analyzer.analyze_volume_price_relationship(stock_code)
    return VolumePriceResponse(**result)


@router.get("/divergence/{stock_code}", response_model=DivergenceResponse)
async def get_divergence(
    stock_code: str,
    db: AsyncSession = Depends(get_db),
) -> DivergenceResponse:
    """获取量价背离检测"""
    analyzer = VolumePriceAnalyzer(db)
    result = await analyzer.detect_divergence(stock_code)
    return DivergenceResponse(**result)


@router.get("/chip/{stock_code}", response_model=ChipDistributionResponse)
async def get_chip_distribution(
    stock_code: str,
    db: AsyncSession = Depends(get_db),
) -> ChipDistributionResponse:
    """获取筹码分布"""
    analyzer = VolumePriceAnalyzer(db)
    result = await analyzer.analyze_chip_distribution(stock_code)
    return ChipDistributionResponse(**result)

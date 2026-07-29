"""
股票相关 API
"""

from typing import List, Optional

from app.db.connection import get_db
from app.schemas.stock import KLineData, StockCreate, StockListResponse, StockResponse
from app.services.stock_service import StockService
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("", response_model=StockListResponse)
async def get_stocks(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    industry: Optional[str] = Query(None, description="行业筛选"),
    db: AsyncSession = Depends(get_db),
) -> StockListResponse:
    """
    获取股票列表
    """
    service = StockService(db)
    stocks, total = await service.get_stocks(
        page=page,
        size=size,
        keyword=keyword,
        industry=industry,
    )
    return StockListResponse(
        total=total,
        items=[StockResponse.model_validate(s) for s in stocks],
    )


@router.get("/{code}", response_model=StockResponse)
async def get_stock(
    code: str,
    db: AsyncSession = Depends(get_db),
) -> StockResponse:
    """
    获取股票详情
    """
    service = StockService(db)
    stock = await service.get_stock_by_code(code)
    if not stock:
        raise HTTPException(status_code=404, detail="股票不存在")
    return StockResponse.model_validate(stock)


@router.get("/{code}/kline", response_model=List[KLineData])
async def get_kline(
    code: str,
    period: str = Query("day", regex="^(day|week|month)$"),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
) -> List[KLineData]:
    """
    获取股票K线数据
    """
    service = StockService(db)
    data = await service.get_kline_data(
        code=code,
        period=period,
        limit=limit,
    )
    return data


@router.post("", response_model=StockResponse)
async def create_stock(
    stock_data: StockCreate,
    db: AsyncSession = Depends(get_db),
) -> StockResponse:
    """
    创建股票（内部使用）
    """
    service = StockService(db)
    stock = await service.create_stock(stock_data)
    return StockResponse.model_validate(stock)

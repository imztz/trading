"""
订阅管理 API
"""


from app.api.v1.auth import get_current_user
from app.db.connection import get_db
from app.models.user import User
from app.schemas.subscription import (
    SubscriptionCreate,
    SubscriptionListResponse,
    SubscriptionResponse,
    SubscriptionUpdate,
)
from app.services.subscription_service import SubscriptionService
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("", response_model=SubscriptionListResponse)
async def get_subscriptions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubscriptionListResponse:
    """
    获取当前用户的订阅列表
    """
    service = SubscriptionService(db)
    subscriptions = await service.get_user_subscriptions(current_user.id)
    return SubscriptionListResponse(
        max_limit=10,
        current_count=len(subscriptions),
        items=[SubscriptionResponse.model_validate(s) for s in subscriptions],
    )


@router.post("", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
async def create_subscription(
    subscription_data: SubscriptionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubscriptionResponse:
    """
    添加股票订阅
    """
    service = SubscriptionService(db)

    # 检查是否已达上限
    count = await service.get_subscription_count(current_user.id)
    if count >= 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已达到最大订阅数量限制（10只）",
        )

    subscription = await service.create_subscription(current_user.id, subscription_data)
    return SubscriptionResponse.model_validate(subscription)


@router.put("/{subscription_id}", response_model=SubscriptionResponse)
async def update_subscription(
    subscription_id: int,
    update_data: SubscriptionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubscriptionResponse:
    """
    更新订阅设置
    """
    service = SubscriptionService(db)
    subscription = await service.update_subscription(subscription_id, current_user.id, update_data)
    if not subscription:
        raise HTTPException(status_code=404, detail="订阅不存在")
    return SubscriptionResponse.model_validate(subscription)


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subscription(
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """
    取消订阅
    """
    service = SubscriptionService(db)
    success = await service.delete_subscription(subscription_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="订阅不存在")
    return None

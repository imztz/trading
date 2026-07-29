"""
用户相关 API
"""

from app.api.v1.auth import get_current_user
from app.db.connection import get_db
from app.models.user import User
from app.schemas.user import UserEmailSettings, UserResponse, UserUpdate
from app.services.user_service import UserService
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    获取当前用户信息
    """
    return UserResponse.model_validate(current_user)


@router.put("/me", response_model=UserResponse)
async def update_user_info(
    update_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    更新用户信息
    """
    service = UserService(db)
    user = await service.update_user(current_user.id, update_data)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return UserResponse.model_validate(user)


@router.get("/me/email-settings", response_model=UserEmailSettings)
async def get_email_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserEmailSettings:
    """
    获取邮箱设置
    """
    service = UserService(db)
    settings = await service.get_email_settings(current_user.id)
    return settings


@router.put("/me/email-settings", response_model=UserEmailSettings)
async def update_email_settings(
    settings_data: UserEmailSettings,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserEmailSettings:
    """
    更新邮箱设置
    """
    service = UserService(db)
    settings = await service.update_email_settings(current_user.id, settings_data)
    return settings

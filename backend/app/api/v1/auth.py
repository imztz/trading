"""
认证相关 API
"""

from typing import Any

from app.core.security import create_access_token, create_refresh_token, verify_access_token
from app.db.connection import get_db
from app.models.user import User
from app.schemas.user import TokenResponse, UserCreate, UserResponse
from app.services.auth_service import AuthService
from app.services.user_service import UserService
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    from typing import Any
        获取当前登录用户

        Args:
            token: JWT Token
            db: 数据库会话

        Returns:
            当前用户

        Raises:
            HTTPException: 认证失败
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )

    user_id = verify_access_token(token)
    if user_id is None:
        raise credentials_exception

    service = UserService(db)
    user = await service.get_user_by_id(user_id)
    if user is None:
        raise credentials_exception

    return user


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """
    用户注册
    """
    service = AuthService(db)

    # 检查邮箱是否已存在
    existing_user = await service.get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该邮箱已被注册",
        )

    user = await service.create_user(user_data)
    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    用户登录
    """
    service = AuthService(db)
    user = await service.authenticate_user(form_data.username, form_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 生成 JWT Tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    create_refresh_token(user.id)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=900,  # 15分钟
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_token: str,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    刷新 Access Token
    """
    from app.core.security import verify_refresh_token

    user_id = verify_refresh_token(refresh_token)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌",
        )

    service = UserService(db)
    user = await service.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
        )

    # 生成新的 Access Token
    new_access_token = create_access_token(data={"sub": str(user.id)})

    return TokenResponse(
        access_token=new_access_token,
        token_type="bearer",
        expires_in=900,  # 15分钟
    )


@router.post("/password-reset")
async def request_password_reset(
    email: str,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """
    请求密码重置（发送邮件）
    """
    # TODO: 实现密码重置逻辑
    return {"message": "密码重置邮件已发送"}


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    获取当前登录用户信息
    """
    return UserResponse.model_validate(current_user)

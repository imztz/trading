"""
认证服务
"""

from datetime import datetime
from typing import Optional

from app.models.user import User, UserEmailSetting
from app.schemas.user import UserCreate
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """认证服务类"""

    def __init__(self, db: AsyncSession):
        self.db = db

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def get_password_hash(password: str) -> str:
        """获取密码哈希"""
        return pwd_context.hash(password)

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        query = select(User).where(User.email == email)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create_user(self, user_data: UserCreate) -> User:
        """创建用户"""
        # 创建用户
        hashed_password = self.get_password_hash(user_data.password)
        user = User(
            email=user_data.email,
            hashed_password=hashed_password,
            nickname=user_data.nickname,
        )
        self.db.add(user)
        await self.db.flush()  # 获取user.id

        # 创建默认邮箱设置
        email_setting = UserEmailSetting(
            user_id=user.id,
            email=user_data.email,
        )
        self.db.add(email_setting)

        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def authenticate_user(
        self,
        email: str,
        password: str,
    ) -> Optional[User]:
        """验证用户"""
        user = await self.get_user_by_email(email)
        if not user:
            return None
        if not self.verify_password(password, user.hashed_password):
            return None

        # 更新最后登录时间
        user.last_login_at = datetime.utcnow()
        await self.db.commit()

        return user

    async def create_access_token(self, user: User) -> str:
        """创建访问令牌（简化版）"""
        # TODO: 使用 JWT 实现完整逻辑
        # 这里先返回一个简单的token
        import secrets

        return secrets.token_urlsafe(32)

"""
用户服务
"""

from typing import Optional

from app.models.user import User, UserEmailSetting
from app.schemas.user import UserEmailSettings, UserUpdate
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class UserService:
    """用户服务类"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        query = select(User).where(User.id == user_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def update_user(
        self,
        user_id: int,
        update_data: UserUpdate,
    ) -> Optional[User]:
        """更新用户信息"""
        query = select(User).where(User.id == user_id)
        result = await self.db.execute(query)
        user = result.scalar_one_or_none()

        if not user:
            return None

        if update_data.nickname is not None:
            user.nickname = update_data.nickname

        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def get_email_settings(self, user_id: int) -> UserEmailSettings:
        """获取邮箱设置"""
        query = select(UserEmailSetting).where(UserEmailSetting.user_id == user_id)
        result = await self.db.execute(query)
        setting = result.scalar_one_or_none()

        if not setting:
            # 返回默认设置
            return UserEmailSettings(
                email="",
                email_enabled=True,
                push_time="09:30",
            )

        return UserEmailSettings(
            email=setting.email,
            email_enabled=setting.email_enabled,
            push_time=setting.push_time,
        )

    async def update_email_settings(
        self,
        user_id: int,
        settings_data: UserEmailSettings,
    ) -> UserEmailSettings:
        """更新邮箱设置"""
        query = select(UserEmailSetting).where(UserEmailSetting.user_id == user_id)
        result = await self.db.execute(query)
        setting = result.scalar_one_or_none()

        if setting:
            # 更新现有设置
            setting.email = settings_data.email
            setting.email_enabled = settings_data.email_enabled
            setting.push_time = settings_data.push_time
        else:
            # 创建设置
            setting = UserEmailSetting(
                user_id=user_id,
                email=settings_data.email,
                email_enabled=settings_data.email_enabled,
                push_time=settings_data.push_time,
            )
            self.db.add(setting)

        await self.db.commit()
        await self.db.refresh(setting)

        return UserEmailSettings(
            email=setting.email,
            email_enabled=setting.email_enabled,
            push_time=setting.push_time,
        )

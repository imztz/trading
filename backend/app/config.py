"""
配置管理模块
使用 pydantic-settings 管理环境变量和配置
"""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置类"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # 忽略额外的环境变量
    )

    # 应用基础配置
    APP_NAME: str = "股票数据分析平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, description="调试模式")
    LOG_LEVEL: str = Field(default="INFO", description="日志级别")
    SECRET_KEY: str = Field(default="your-secret-key-change-this", description="应用密钥")

    # 数据库配置
    DATABASE_URL: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/stock_db",
        description="PostgreSQL连接URL",
    )
    REDIS_URL: str = Field(default="redis://localhost:6379/0", description="Redis连接URL")

    # 内部模型配置
    INTERNAL_MODEL_URL: Optional[str] = Field(default=None, description="公司内部模型接口地址")
    INTERNAL_MODEL_KEY: Optional[str] = Field(default=None, description="公司内部模型API Key")
    INTERNAL_MODEL_NAME: str = Field(default="default", description="模型名称")
    AI_TEMPERATURE: float = Field(default=0.2, description="AI分析温度参数，越低越稳定")
    OUTPUT_LANGUAGE: str = Field(default="中文", description="AI分析报告输出语言")

    # 邮件配置
    SMTP_HOST: str = Field(default="smtp.qq.com", description="SMTP服务器")
    SMTP_PORT: int = Field(default=587, description="SMTP端口")
    SMTP_USER: Optional[str] = Field(default=None, description="发件人邮箱")
    SMTP_PASSWORD: Optional[str] = Field(default=None, description="邮箱授权码")
    EMAIL_FROM_NAME: str = Field(default="股票晨报", description="发件人名称")

    # 股票数据配置
    MAX_SUBSCRIPTION_STOCKS: int = Field(default=10, description="最大关注股票数")
    DATA_RETENTION_DAYS: int = Field(default=365, description="数据保留天数")
    DATA_VENDORS: str = Field(default="akshare,mock", description="数据供应商顺序，逗号分隔")

    # API配置
    API_V1_PREFIX: str = "/api/v1"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天

    @property
    def async_database_url(self) -> str:
        """获取异步数据库URL"""
        # 将 postgresql:// 替换为 postgresql+asyncpg://
        url = self.DATABASE_URL
        if url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return url


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（单例模式）"""
    return Settings()


# 导出配置实例
settings = get_settings()

#!/usr/bin/env python3
"""
股票数据分析平台 - 整体功能测试
全面测试系统各个模块的功能

使用方法:
    python scripts/full_system_test.py

测试内容:
    1. 环境检查
    2. 数据库连接
    3. 核心模块导入
    4. 业务逻辑测试
    5. 集成测试
"""

import asyncio
import logging
import sys
from datetime import date, datetime
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# 测试统计
test_results = {"passed": 0, "failed": 0, "skipped": 0, "total": 0}


def test_section(name: str):
    """打印测试章节"""
    print("\n" + "=" * 70)
    print(f"📋 {name}")
    print("=" * 70)


def test_case(name: str, success: bool, message: str = "", critical: bool = False):
    """记录测试结果"""
    test_results["total"] += 1

    if success:
        test_results["passed"] += 1
        status = "✅ PASS"
    else:
        if critical:
            test_results["failed"] += 1
            status = "❌ FAIL (Critical)"
        else:
            test_results["failed"] += 1
            status = "❌ FAIL"

    print(f"  {status} - {name}")
    if message:
        print(f"       {message}")

    return success


# ==================== 测试 1: 环境检查 ====================
def test_environment():
    """测试环境配置"""
    test_section("1. 环境检查")

    # Python 版本
    import platform

    py_version = platform.python_version()
    version_ok = tuple(map(int, py_version.split("."))) >= (3, 9)
    test_case("Python 版本", version_ok, f"当前: {py_version}, 需要: >= 3.9", critical=True)

    # 检查关键依赖
    dependencies = [
        ("fastapi", "FastAPI"),
        ("sqlalchemy", "SQLAlchemy"),
        ("pydantic", "Pydantic"),
        ("pandas", "Pandas"),
        ("numpy", "NumPy"),
        ("akshare", "AKShare"),
        ("talib", "TA-Lib"),
        ("jose", "python-jose"),
        ("passlib", "passlib"),
        ("bcrypt", "bcrypt"),
        ("jinja2", "Jinja2"),
        ("apscheduler", "APScheduler"),
    ]

    for module, name in dependencies:
        try:
            __import__(module)
            test_case(f"依赖: {name}", True)
        except ImportError as e:
            test_case(f"依赖: {name}", False, str(e), critical=True)


# ==================== 测试 2: 配置检查 ====================
def test_configuration():
    """测试配置加载"""
    test_section("2. 配置检查")

    try:
        from backend.app.config import settings

        # 应用配置
        test_case("应用配置", True, f"APP_NAME: {settings.APP_NAME}, DEBUG: {settings.DEBUG}")

        # 数据库配置
        db_ok = settings.DATABASE_URL is not None
        test_case(
            "数据库配置",
            db_ok,
            f"DATABASE_URL: {settings.DATABASE_URL[:30]}..." if db_ok else "未配置",
            critical=True,
        )

        # 邮件配置
        smtp_ok = all([settings.SMTP_HOST, settings.SMTP_USER, settings.SMTP_PASSWORD])
        test_case(
            "邮件配置",
            smtp_ok,
            f"SMTP_HOST: {settings.SMTP_HOST}, USER: {settings.SMTP_USER}" if smtp_ok else "部分未配置",
        )

        # 安全密钥
        secret_ok = settings.SECRET_KEY and settings.SECRET_KEY != "your-secret-key-change-this"
        test_case("安全密钥", secret_ok, "已配置" if secret_ok else "使用默认密钥，请修改！")

    except Exception as e:
        test_case("配置加载", False, str(e), critical=True)


# ==================== 测试 3: 数据库模型 ====================
def test_database_models():
    """测试数据库模型"""
    test_section("3. 数据库模型")

    try:
        # 使用统一的导入路径避免重复定义
        from backend.app.models.ai_cache import AIAnalysisCache
        from backend.app.models.base import Base
        from backend.app.models.email import EmailPushRecord
        from backend.app.models.news import StockNews
        from backend.app.models.stock import Stock, StockDailyData, StockIndicator
        from backend.app.models.subscription import Subscription
        from backend.app.models.user import User, UserEmailSetting

        # 检查所有表
        tables = Base.metadata.tables
        expected_tables = [
            "users",
            "user_email_settings",
            "stocks",
            "stock_daily_data",
            "stock_indicators",
            "subscriptions",
            "email_push_records",
            "stock_news",
            "ai_analysis_cache",
        ]

        for table in expected_tables:
            test_case(
                f"表: {table}", table in tables, f"存在" if table in tables else "缺失", critical=True
            )

        # 测试模型实例化
        user = User(email="test@example.com", hashed_password="test")
        test_case("User 模型实例化", user.email == "test@example.com")

        stock = Stock(code="600519", name="贵州茅台")
        test_case("Stock 模型实例化", stock.code == "600519")

    except Exception as e:
        test_case("模型导入", False, str(e), critical=True)


# ==================== 测试 4: Schemas ====================
def test_schemas():
    """测试 Pydantic Schemas"""
    test_section("4. 数据 Schemas")

    try:
        from backend.app.schemas.analysis import AIAnalysisResponse, IndicatorResponse
        from backend.app.schemas.stock import KLineData, StockResponse
        from backend.app.schemas.subscription import SubscriptionResponse
        from backend.app.schemas.user import TokenResponse, UserResponse

        # 测试 KLineData
        kline = KLineData(
            date=date.today(), open=1600.0, high=1650.0, low=1580.0, close=1620.0, volume=1000000
        )
        test_case("KLineData Schema", kline.close == 1620.0)

        # 测试 UserResponse
        user_data = UserResponse(
            id=1, email="test@example.com", nickname="测试用户", is_active=True, email_verified=False
        )
        test_case("UserResponse Schema", user_data.id == 1)

        # 测试 TokenResponse
        token = TokenResponse(access_token="test_token", token_type="bearer", expires_in=900)
        test_case("TokenResponse Schema", token.expires_in == 900)

    except Exception as e:
        test_case("Schema 测试", False, str(e))


# ==================== 测试 5: 安全模块 ====================
def test_security():
    """测试安全模块"""
    test_section("5. 安全模块")

    try:
        from backend.app.core.security import (
            create_access_token,
            get_password_hash,
            verify_access_token,
            verify_password,
        )

        # 密码哈希 (bcrypt 限制 72 字节)
        password = "test123"  # 短密码避免长度限制
        hashed = get_password_hash(password)
        verify_ok = verify_password(password, hashed)
        test_case("密码哈希与验证", verify_ok, f"哈希长度: {len(hashed)}")

        # JWT Token
        token = create_access_token({"sub": "1"})
        user_id = verify_access_token(token)
        test_case("JWT Token 生成与验证", user_id == 1, f"Token 长度: {len(token)}, 解析用户ID: {user_id}")

    except Exception as e:
        test_case("安全模块", False, str(e))


# ==================== 测试 6: 技术指标 ====================
def test_indicators():
    """测试技术指标计算"""
    test_section("6. 技术指标计算")

    try:
        import numpy as np
        import pandas as pd

        from backend.app.core.analysis.indicators import IndicatorCalculator

        # 生成测试数据
        np.random.seed(42)
        dates = pd.date_range(end="2026-07-27", periods=100, freq="D")
        close = 100 + np.cumsum(np.random.randn(100) * 2)

        df = pd.DataFrame(
            {
                "date": dates,
                "open": close - np.abs(np.random.randn(100)),
                "high": close + np.abs(np.random.randn(100) * 2),
                "low": close - np.abs(np.random.randn(100) * 2),
                "close": close,
                "volume": np.random.randint(1000000, 10000000, 100),
            }
        )

        # 计算指标
        result = IndicatorCalculator.calculate_all(df)

        test_case(
            "指标计算",
            result is not None,
            f"MA5: {result.ma.ma5:.2f}, MACD: {result.macd.signal}" if result else "失败",
        )

        # 趋势分析
        trend = IndicatorCalculator.calculate_trend(df, result)
        test_case(
            "趋势分析",
            "short_term" in trend,
            f"短期: {trend.get('short_term')}, 强度: {trend.get('strength')}",
        )

    except Exception as e:
        test_case("技术指标", False, str(e))


# ==================== 测试 7: 邮件服务 ====================
def test_email_service():
    """测试邮件服务"""
    test_section("7. 邮件服务")

    try:
        from backend.app.core.notifications.email_sender import EmailConfig, EmailSender

        # 配置创建
        config = EmailConfig(
            smtp_host="smtp.qq.com",
            smtp_port=587,
            username="test@qq.com",
            password="test_auth",
        )
        test_case("EmailConfig 创建", True)

        # 发送器创建
        sender = EmailSender(config)
        test_case("EmailSender 创建", sender is not None)

        # 测试备用模板渲染
        from unittest.mock import MagicMock

        from backend.app.core.notifications.report_generator import ReportGenerator

        generator = ReportGenerator(MagicMock())
        html = generator._render_fallback_html(date.today(), [])
        text = generator._render_fallback_text(date.today(), [])

        test_case(
            "备用模板渲染", len(html) > 0 and len(text) > 0, f"HTML: {len(html)} 字符, 文本: {len(text)} 字符"
        )

    except Exception as e:
        test_case("邮件服务", False, str(e))


# ==================== 测试 8: 定时任务 ====================
def test_scheduler():
    """测试定时任务"""
    test_section("8. 定时任务")

    try:
        from scheduler import init_scheduler, is_trading_day

        # 交易日判断
        test_cases = [
            (date(2026, 7, 25), False, "周六"),  # 周六
            (date(2026, 7, 26), False, "周日"),  # 周日
            (date(2026, 7, 27), True, "周一"),  # 周一
        ]

        for test_date, expected, desc in test_cases:
            result = is_trading_day(test_date)
            test_case(
                f"交易日判断 - {desc}", result == expected, f"{test_date}: {'交易日' if result else '非交易日'}"
            )

        # 调度器
        scheduler = init_scheduler()
        jobs = scheduler.get_jobs()
        test_case("调度器初始化", len(jobs) > 0, f"任务数: {len(jobs)}")

    except Exception as e:
        test_case("定时任务", False, str(e))


# ==================== 测试 9: 新闻获取 ====================
def test_news_service():
    """测试新闻获取"""
    test_section("9. 新闻获取")

    try:
        from backend.app.core.notifications.news_fetcher import NewsFetcher, NewsItem

        # 创建获取器
        fetcher = NewsFetcher()
        test_case("NewsFetcher 创建", fetcher is not None)

        # 创建新闻项
        news = NewsItem(title="测试新闻", content="测试内容", source="测试来源")
        test_case("NewsItem 创建", news.title == "测试新闻")

        # 缓存功能
        fetcher.cache["test"] = (datetime.now(), [news])
        cached = fetcher.cache.get("test")
        test_case("缓存功能", cached is not None)

    except Exception as e:
        test_case("新闻服务", False, str(e))


# ==================== 测试 10: API 路由 ====================
def test_api_routes():
    """测试 API 路由"""
    test_section("10. API 路由")

    try:
        from fastapi.routing import APIRoute

        from backend.app.api.v1 import router

        routes = [r for r in router.routes if isinstance(r, APIRoute)]

        # 统计路由
        route_info = {}
        for route in routes:
            path = route.path
            methods = list(route.methods)
            route_info[f"{methods[0]} {path}"] = route.name

        test_case("API 路由加载", len(routes) > 0, f"路由数: {len(routes)}")

        # 检查关键路由
        key_routes = [
            "/stocks",
            "/analysis",
            "/auth/login",
            "/subscriptions",
        ]

        for key in key_routes:
            found = any(key in path for path in route_info.keys())
            test_case(f"路由: {key}", found)

    except Exception as e:
        test_case("API 路由", False, str(e))


# ==================== 测试 11: 文档和文件 ====================
def test_documentation():
    """测试文档和配置文件"""
    test_section("11. 文档和配置")

    docs_dir = Path(__file__).parent.parent / "docs"
    root_dir = Path(__file__).parent.parent

    required_docs = [
        (root_dir / "plan.md", "项目计划"),
        (docs_dir / "api-design.md", "API设计"),
        (docs_dir / "database-design.md", "数据库设计"),
        (docs_dir / "email-setup-guide.md", "邮箱配置指南"),
    ]

    for filepath, desc in required_docs:
        exists = filepath.exists()
        test_case(f"文档: {desc}", exists)

    # 检查配置文件
    root = Path(__file__).parent.parent
    config_files = [
        (".env.example", "环境变量示例"),
        ("requirements.txt", "Python依赖"),
        ("Dockerfile", "Docker配置"),
        ("docker-compose.yml", "Compose配置"),
        ("README.md", "项目说明"),
    ]

    for filename, desc in config_files:
        exists = (root / filename).exists()
        test_case(f"配置: {desc}", exists, critical=filename in ["requirements.txt", "Dockerfile"])


# ==================== 主函数 ====================
def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("🧪 股票数据分析平台 - 整体功能测试")
    print("=" * 70)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # 运行所有测试
    test_environment()
    test_configuration()
    test_database_models()
    test_schemas()
    test_security()
    test_indicators()
    test_email_service()
    test_scheduler()
    test_news_service()
    test_api_routes()
    test_documentation()

    # 打印总结
    print("\n" + "=" * 70)
    print("📊 测试总结")
    print("=" * 70)

    total = test_results["total"]
    passed = test_results["passed"]
    failed = test_results["failed"]

    print(f"总测试数: {total}")
    print(f"通过: {passed} ✅")
    print(f"失败: {failed} ❌")

    if total > 0:
        pass_rate = (passed / total) * 100
        print(f"通过率: {pass_rate:.1f}%")

        if pass_rate >= 90:
            print("\n🎉 优秀！系统功能完善。")
        elif pass_rate >= 70:
            print("\n✅ 良好！系统基本可用。")
        else:
            print("\n⚠️  警告！部分功能异常，请检查。")

    print("=" * 70)

    return failed == 0


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n测试被中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n测试异常: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)

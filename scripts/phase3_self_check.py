#!/usr/bin/env python3
"""
Phase 3 自检测试脚本
测试邮件推送系统的核心功能
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

import asyncio
import logging
from datetime import date, datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# 测试计数器
tests_passed = 0
tests_failed = 0


def test_result(name: str, success: bool, message: str = ""):
    """记录测试结果"""
    global tests_passed, tests_failed
    if success:
        tests_passed += 1
        print(f"✅ {name}")
        if message:
            print(f"   {message}")
    else:
        tests_failed += 1
        print(f"❌ {name}")
        if message:
            print(f"   错误: {message}")
    print()


async def test_email_config():
    """测试邮件配置加载"""
    print("=" * 60)
    print("测试 1: 邮件配置加载")
    print("=" * 60)

    try:
        from app.config import settings

        config_check = []
        if settings.SMTP_HOST:
            config_check.append(f"SMTP_HOST: {settings.SMTP_HOST}")
        if settings.SMTP_PORT:
            config_check.append(f"SMTP_PORT: {settings.SMTP_PORT}")
        if settings.SMTP_USER:
            config_check.append(f"SMTP_USER: {settings.SMTP_USER}")
        if settings.SMTP_PASSWORD:
            config_check.append(f"SMTP_PASSWORD: 已设置 ({len(settings.SMTP_PASSWORD)}位)")

        if config_check:
            test_result("邮件配置加载", True, "\n   ".join([""] + config_check))
        else:
            test_result("邮件配置加载", False, "未配置邮件参数，请检查 .env 文件")
    except Exception as e:
        test_result("邮件配置加载", False, str(e))


async def test_email_sender():
    """测试邮件发送器"""
    print("=" * 60)
    print("测试 2: 邮件发送器")
    print("=" * 60)

    try:
        from app.core.notifications.email_sender import EmailConfig, EmailSender

        # 测试配置对象创建
        config = EmailConfig(
            smtp_host="smtp.qq.com",
            smtp_port=587,
            username="test@qq.com",
            password="test_auth_code",
        )
        test_result("EmailConfig 创建", True, f"host={config.smtp_host}, port={config.smtp_port}")

        # 测试发送器创建
        sender = EmailSender(config)
        test_result("EmailSender 创建", True, f"config={sender.config.smtp_host}")

    except Exception as e:
        test_result("邮件发送器", False, str(e))


async def test_news_fetcher():
    """测试新闻获取器"""
    print("=" * 60)
    print("测试 3: 新闻获取器")
    print("=" * 60)

    try:
        from app.core.notifications.news_fetcher import NewsFetcher, NewsItem

        # 测试创建
        fetcher = NewsFetcher()
        test_result("NewsFetcher 创建", True, f"cache_ttl={fetcher.cache_ttl}s")

        # 测试 NewsItem 创建
        news = NewsItem(
            title="测试新闻标题",
            content="测试新闻内容",
            source="测试来源",
            url="http://test.com",
        )
        test_result("NewsItem 创建", True, f"title={news.title[:20]}..., source={news.source}")

        # 测试缓存功能
        fetcher.cache["test_key"] = (datetime.now(), [news])
        cached_data = fetcher.cache.get("test_key")
        if cached_data:
            test_result("新闻缓存功能", True, f"缓存条目: {len(cached_data[1])}")
        else:
            test_result("新闻缓存功能", False, "缓存失败")

        # 测试缓存清除
        fetcher.clear_cache()
        if not fetcher.cache:
            test_result("缓存清除", True, "缓存已清空")
        else:
            test_result("缓存清除", False, "缓存未清空")

    except Exception as e:
        test_result("新闻获取器", False, str(e))


async def test_report_generator():
    """测试晨报生成器"""
    print("=" * 60)
    print("测试 4: 晨报生成器")
    print("=" * 60)

    try:
        from app.core.notifications.report_generator import (
            DailyReport,
            ReportGenerator,
            StockReport,
        )

        # 测试 StockReport 创建
        stock_report = StockReport(
            code="600519",
            name="贵州茅台",
            yesterday={
                "open": 1600.0,
                "high": 1650.0,
                "low": 1580.0,
                "close": 1620.0,
                "volume": 1000000,
                "change_percent": 2.5,
            },
            indicators={
                "MA": {"MA5": 1610.0, "MA10": 1600.0},
                "MACD": {"signal": "golden_cross", "signal_text": "金叉"},
            },
            ai_summary="技术面偏多，建议持有",
            ai_suggestion="持有",
            ai_risk="注意回调风险",
            key_levels={"support": 1580, "resistance": 1650},
            news=[],
        )
        test_result(
            "StockReport 创建",
            True,
            f"股票: {stock_report.name} ({stock_report.code}), 建议: {stock_report.ai_suggestion}",
        )

        # 测试 DailyReport 创建
        daily_report = DailyReport(
            user_id=1,
            email="test@qq.com",
            report_date=date.today(),
            subject=f"【股票晨报】{date.today().strftime('%m月%d日')}",
            html_content="<h1>测试HTML</h1>",
            text_content="测试文本",
            stocks=[stock_report],
        )
        test_result(
            "DailyReport 创建", True, f"用户: {daily_report.user_id}, 股票数: {len(daily_report.stocks)}"
        )

        # 测试模板初始化
        from unittest.mock import MagicMock

        mock_db = MagicMock()
        generator = ReportGenerator(mock_db)
        test_result("ReportGenerator 创建", True, f"模板环境: {generator.template_env is not None}")

    except Exception as e:
        test_result("晨报生成器", False, str(e))


async def test_templates():
    """测试邮件模板"""
    print("=" * 60)
    print("测试 5: 邮件模板")
    print("=" * 60)

    try:
        from pathlib import Path

        import jinja2

        template_dir = (
            Path(__file__).parent.parent
            / "backend"
            / "app"
            / "core"
            / "notifications"
            / "templates"
        )

        # 检查 HTML 模板
        html_template = template_dir / "daily_report.html"
        if html_template.exists():
            content = html_template.read_text(encoding="utf-8")
            var_count = content.count("{{")
            test_result("HTML 模板", True, f"文件大小: {len(content)} 字符, 变量数: {var_count}")
        else:
            test_result("HTML 模板", False, f"文件不存在: {html_template}")

        # 检查文本模板
        txt_template = template_dir / "daily_report.txt"
        if txt_template.exists():
            content = txt_template.read_text(encoding="utf-8")
            test_result("纯文本模板", True, f"文件大小: {len(content)} 字符")
        else:
            test_result("纯文本模板", False, f"文件不存在: {txt_template}")

        # 测试模板渲染
        env = jinja2.Environment(loader=jinja2.FileSystemLoader(template_dir))

        try:
            html_tmpl = env.get_template("daily_report.html")
            test_result("HTML 模板加载", True)
        except Exception as e:
            test_result("HTML 模板加载", False, str(e))

        try:
            txt_tmpl = env.get_template("daily_report.txt")
            test_result("文本模板加载", True)
        except Exception as e:
            test_result("文本模板加载", False, str(e))

    except Exception as e:
        test_result("邮件模板", False, str(e))


async def test_scheduler():
    """测试定时任务"""
    print("=" * 60)
    print("测试 6: 定时任务")
    print("=" * 60)

    try:
        # 测试交易日判断
        from datetime import date

        from scheduler import init_scheduler, is_trading_day

        # 测试周末
        saturday = date(2026, 7, 25)  # 周六
        sunday = date(2026, 7, 26)  # 周日
        monday = date(2026, 7, 27)  # 周一

        test_result("交易日判断 - 周六", not is_trading_day(saturday), f"{saturday} 是周六，应该不是交易日")

        test_result("交易日判断 - 周日", not is_trading_day(sunday), f"{sunday} 是周日，应该不是交易日")

        test_result("交易日判断 - 周一", is_trading_day(monday), f"{monday} 是周一，应该是交易日")

        # 测试调度器初始化
        scheduler = init_scheduler()
        jobs = scheduler.get_jobs()
        test_result("调度器初始化", True, f"注册任务数: {len(jobs)}")

        # 检查任务
        if jobs:
            job_names = [job.name for job in jobs]
            test_result("定时任务注册", "每日晨报推送" in job_names, f"任务列表: {', '.join(job_names)}")

    except Exception as e:
        test_result("定时任务", False, str(e))


async def test_integration():
    """测试集成"""
    print("=" * 60)
    print("测试 7: 集成测试")
    print("=" * 60)

    try:
        from app.core.notifications import (
            DailyReport,
            EmailConfig,
            EmailSender,
            NewsFetcher,
            NewsItem,
            ReportGenerator,
        )

        test_result("模块导入", True, "所有类导入成功")

        # 测试完整的晨报生成流程（模拟）
        from unittest.mock import MagicMock

        # 创建模拟数据库会话
        mock_db = MagicMock()

        # 创建生成器
        generator = ReportGenerator(mock_db)

        # 创建测试股票报告
        from app.core.notifications.report_generator import StockReport

        stock_report = StockReport(
            code="600519",
            name="贵州茅台",
            yesterday={
                "close": 1620.0,
                "change_percent": 2.5,
            },
            indicators={},
            ai_summary="测试分析",
            ai_suggestion="持有",
            ai_risk="注意风险",
            key_levels={},
            news=[],
        )

        # 测试模板渲染
        html = generator._render_html_template(date.today(), [stock_report])
        text = generator._render_text_template(date.today(), [stock_report])

        test_result(
            "完整流程 - 模板渲染",
            len(html) > 0 and len(text) > 0,
            f"HTML: {len(html)} 字符, 文本: {len(text)} 字符",
        )

    except Exception as e:
        test_result("集成测试", False, str(e))


async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("Phase 3 自检测试")
    print("股票数据分析平台 - 邮件推送系统")
    print("=" * 60)
    print()

    # 运行所有测试
    await test_email_config()
    await test_email_sender()
    await test_news_fetcher()
    await test_report_generator()
    await test_templates()
    await test_scheduler()
    await test_integration()

    # 打印总结
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    total = tests_passed + tests_failed
    print(f"总测试数: {total}")
    print(f"通过: {tests_passed} ✅")
    print(f"失败: {tests_failed} ❌")
    print(f"通过率: {tests_passed/total*100:.1f}%" if total > 0 else "N/A")
    print()

    if tests_failed == 0:
        print("🎉 所有测试通过！Phase 3 功能正常。")
    else:
        print(f"⚠️  有 {tests_failed} 个测试失败，请检查上述错误。")
    print()

    return tests_failed == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)

#!/usr/bin/env python3
"""
邮件发送测试脚本
用于手动测试邮件发送功能和晨报生成

使用方法:
    python scripts/test_email.py --email your@qq.com --stock 600519

或者测试完整晨报:
    python scripts/test_email.py --email your@qq.com --full-report
"""

import argparse
import asyncio
import sys
from datetime import date
from pathlib import Path

# 添加项目根目录到路径（支持 backend.app 绝对导入）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

from app.config import settings
from app.core.notifications.email_sender import EmailConfig, EmailSender
from app.core.notifications.report_generator import ReportGenerator
from app.db.connection import AsyncSessionLocal, init_db


async def test_email_connection():
    """测试邮件服务器连接"""
    print("\n" + "=" * 50)
    print("测试邮件服务器连接")
    print("=" * 50)

    sender = EmailSender()
    success = await sender.test_connection()

    if success:
        print("✅ SMTP 连接测试通过！")
    else:
        print("❌ SMTP 连接测试失败")
        print(f"\n请检查配置:")
        print(f"  SMTP_HOST: {settings.SMTP_HOST}")
        print(f"  SMTP_PORT: {settings.SMTP_PORT}")
        print(f"  SMTP_USER: {settings.SMTP_USER}")
        print(f"  SMTP_PASSWORD: {'已设置' if settings.SMTP_PASSWORD else '未设置'}")

    return success


async def test_send_simple_email(to_email: str):
    """发送简单测试邮件"""
    print("\n" + "=" * 50)
    print(f"发送测试邮件到: {to_email}")
    print("=" * 50)

    sender = EmailSender()

    html_content = f"""
    <h2>股票数据分析平台 - 测试邮件</h2>
    <p>这是一封测试邮件。</p>
    <p>发送时间: {date.today()}</p>
    <p>如果您收到此邮件，说明邮件配置正确！</p>
    """

    text_content = f"""
股票数据分析平台 - 测试邮件

这是一封测试邮件。
发送时间: {date.today()}
如果您收到此邮件，说明邮件配置正确！
"""

    success = await sender.send_email(
        to_email=to_email,
        subject="【测试】股票数据分析平台邮件测试",
        html_content=html_content,
        text_content=text_content,
    )

    if success:
        print(f"✅ 测试邮件发送成功！请检查 {to_email} 收件箱")
    else:
        print(f"❌ 测试邮件发送失败")

    return success


async def test_generate_report(user_id: int = 1):
    """测试晨报生成"""
    print("\n" + "=" * 50)
    print(f"测试晨报生成 (用户ID: {user_id})")
    print("=" * 50)

    async with AsyncSessionLocal() as db:
        generator = ReportGenerator(db)
        report = await generator.generate_daily_report(user_id)

        if report:
            print(f"✅ 晨报生成成功！")
            print(f"  邮箱: {report.email}")
            print(f"  股票数: {len(report.stocks)}")
            print(f"  主题: {report.subject}")
            print(f"\n  HTML内容长度: {len(report.html_content)} 字符")
            print(f"  文本内容长度: {len(report.text_content)} 字符")

            # 打印第一只股票的信息
            if report.stocks:
                stock = report.stocks[0]
                print(f"\n  第一只股票: {stock.name} ({stock.code})")
                print(f"    AI建议: {stock.ai_suggestion}")
                print(f"    新闻数: {len(stock.news)}")
        else:
            print("❌ 晨报生成失败")
            print("可能原因:")
            print("  - 用户未启用邮件推送")
            print("  - 用户没有订阅股票")
            print("  - 数据库中没有股票数据")

        return report


async def test_send_full_report(to_email: str, user_id: int = 1):
    """发送完整晨报"""
    print("\n" + "=" * 50)
    print(f"发送完整晨报到: {to_email}")
    print("=" * 50)

    # 生成晨报
    async with AsyncSessionLocal() as db:
        generator = ReportGenerator(db)
        report = await generator.generate_daily_report(user_id)

        if not report:
            print("❌ 晨报生成失败，无法发送")
            return False
        # 更新邮箱地址
        report.email = to_email

        # 发送邮件
        sender = EmailSender()
        success = await sender.send_email(
            to_email=to_email,
            subject=report.subject,
            html_content=report.html_content,
            text_content=report.text_content,
        )

        if success:
            print(f"✅ 晨报发送成功！请检查 {to_email} 收件箱")
        else:
            print(f"❌ 晨报发送失败")

        return success


def main():
    parser = argparse.ArgumentParser(description="邮件发送测试工具")
    parser.add_argument("--email", type=str, help="收件人邮箱")
    parser.add_argument("--test-connection", action="store_true", help="测试SMTP连接")
    parser.add_argument("--simple", action="store_true", help="发送简单测试邮件")
    parser.add_argument("--full-report", action="store_true", help="发送完整晨报")
    parser.add_argument("--user-id", type=int, default=1, help="用户ID（默认1）")
    parser.add_argument("--init-db", action="store_true", help="初始化数据库")

    args = parser.parse_args()

    if args.init_db:
        print("初始化数据库...")
        asyncio.run(init_db())
        print("数据库初始化完成")
        return

    if args.test_connection:
        asyncio.run(test_email_connection())
        return

    if not args.email:
        print("错误: 请提供邮箱地址 (--email)")
        parser.print_help()
        return

    if args.simple:
        asyncio.run(test_send_simple_email(args.email))
    elif args.full_report:
        asyncio.run(test_send_full_report(args.email, args.user_id))
    else:
        # 默认：测试连接 + 简单邮件
        asyncio.run(test_email_connection())
        asyncio.run(test_send_simple_email(args.email))


if __name__ == "__main__":
    main()

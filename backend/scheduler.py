"""
APScheduler 定时任务配置
用于每日自动发送股票晨报
"""

import asyncio
import logging
from datetime import date, datetime
from typing import Optional

from app.core.notifications.email_sender import email_sender
from app.core.notifications.report_generator import ReportGenerator
from app.db.connection import AsyncSessionLocal
from app.models.email import EmailPushRecord
from app.models.user import User, UserEmailSetting
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select

logger = logging.getLogger(__name__)

# 创建调度器
scheduler = AsyncIOScheduler()


def is_trading_day(check_date: Optional[date] = None) -> bool:
    """
    判断是否为A股交易日

    Args:
        check_date: 要检查的日期，默认为今天

    Returns:
        是否为交易日
    """
    if check_date is None:
        check_date = date.today()

    # 周末不是交易日
    if check_date.weekday() >= 5:  # 5=周六, 6=周日
        return False

    # TODO: 法定节假日判断
    # 可以使用 AKShare 获取交易日历
    # 简化版：只判断周末

    return True


async def send_daily_reports() -> None:
    """
    发送每日晨报（早盘）
    在交易日 9:30 执行
    """
    logger.info("=" * 50)
    logger.info("开始执行每日晨报推送任务")
    logger.info("=" * 50)

    # 检查是否为交易日
    if not is_trading_day():
        logger.info("今天不是交易日，跳过推送")
        return

    async with AsyncSessionLocal() as db:
        try:
            # 获取所有启用邮件推送的用户
            result = await db.execute(
                select(User, UserEmailSetting)
                .join(UserEmailSetting, User.id == UserEmailSetting.user_id)
                .where(UserEmailSetting.email_enabled.is_(True))
            )
            users = result.all()

            if not users:
                logger.info("没有启用邮件推送的用户")
                return

            logger.info(f"找到 {len(users)} 个启用邮件推送的用户")

            # 为每个用户生成并发送邮件
            success_count = 0
            fail_count = 0

            for user, email_setting in users:
                try:
                    # 生成晨报
                    report_generator = ReportGenerator(db)
                    report = await report_generator.generate_daily_report(user.id)

                    if not report:
                        logger.warning(f"用户 {user.id} 无晨报内容，跳过")
                        continue

                    # 发送邮件
                    success = await email_sender.send_with_retry(
                        to_email=report.email,
                        subject=report.subject,
                        html_content=report.html_content,
                        text_content=report.text_content,
                        max_retries=3,
                    )

                    # 记录发送结果
                    push_record = EmailPushRecord(
                        user_id=user.id,
                        email=report.email,
                        push_type="morning",
                        stock_codes=",".join([s.code for s in report.stocks]),
                        subject=report.subject,
                        content=report.html_content[:1000],  # 限制长度
                        status="sent" if success else "failed",
                        sent_at=datetime.now() if success else None,
                    )
                    db.add(push_record)
                    await db.commit()

                    if success:
                        success_count += 1
                        logger.info(f"发送成功: {user.email}")
                    else:
                        fail_count += 1
                        logger.error(f"发送失败: {user.email}")

                except Exception as e:
                    logger.error(f"处理用户 {user.id} 时出错: {e}")
                    fail_count += 1
                    continue

            logger.info("=" * 50)
            logger.info(f"每日晨报推送任务完成: 成功 {success_count}, 失败 {fail_count}")
            logger.info("=" * 50)

        except Exception as e:
            logger.error(f"发送每日晨报任务失败: {e}")
            await db.rollback()


async def send_evening_reports() -> None:
    """
    发送每日晚报（收盘后）
    在 17:00 执行（可选）
    """
    logger.info("开始执行每日晚报推送任务")

    if not is_trading_day():
        logger.info("今天不是交易日，跳过推送")
        return

    # TODO: 实现晚报逻辑
    # 晚报可以包含当天的完整行情、涨幅排行等
    logger.info("晚报功能待实现")


async def test_scheduler() -> None:
    """测试调度器"""
    logger.info("调度器测试任务执行")
    print(f"[{datetime.now()}] 调度器工作正常")


def init_scheduler() -> AsyncIOScheduler:
    """
    初始化调度器
    添加所有定时任务
    """
    # 早盘晨报：每天 9:30
    scheduler.add_job(
        send_daily_reports,
        trigger=CronTrigger(hour=9, minute=30),
        id="daily_morning_report",
        name="每日晨报推送",
        replace_existing=True,
    )
    logger.info("添加定时任务: 每日晨报推送 (9:30)")

    # 晚报：每天 17:00（可选）
    # scheduler.add_job(
    #     send_evening_reports,
    #     trigger=CronTrigger(hour=17, minute=0),
    #     id='daily_evening_report',
    #     name='每日晚报推送',
    #     replace_existing=True,
    # )

    # 测试任务：每分钟执行一次（调试用，生产环境请注释掉）
    # scheduler.add_job(
    #     test_scheduler,
    #     trigger='interval',
    #     minutes=1,
    #     id='test_job',
    #     name='测试任务',
    # )

    return scheduler


def start_scheduler() -> None:
    """启动调度器"""
    if not scheduler.running:
        scheduler.start()
        logger.info("APScheduler 调度器已启动")

        # 打印所有任务
        jobs = scheduler.get_jobs()
        logger.info(f"当前有 {len(jobs)} 个定时任务:")
        for job in jobs:
            logger.info(f"  - {job.name}: {job.trigger}")
    else:
        logger.warning("调度器已在运行")


def shutdown_scheduler() -> None:
    """关闭调度器"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("APScheduler 调度器已关闭")


# 如果直接运行此文件，执行测试
if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    async def test() -> None:
        """测试调度器"""
        print("测试调度器...")

        # 测试交易日判断
        today = date.today()
        print(f"今天是 {today}，{'是' if is_trading_day(today) else '不是'}交易日")

        # 测试邮件发送
        # await send_daily_reports()

        print("测试完成")

    asyncio.run(test())

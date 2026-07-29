"""
推送通知模块
包含邮件发送、晨报生成、新闻获取
"""

from app.core.notifications.email_sender import EmailConfig, EmailSender
from app.core.notifications.news_fetcher import NewsFetcher, NewsItem
from app.core.notifications.report_generator import DailyReport, ReportGenerator

__all__ = [
    "EmailSender",
    "EmailConfig",
    "ReportGenerator",
    "DailyReport",
    "NewsFetcher",
    "NewsItem",
]

"""
邮件发送服务
使用 aiosmtplib 实现异步 SMTP 邮件发送
"""

import logging
from dataclasses import dataclass
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List, Optional

import aiosmtplib
from app.config import settings

logger = logging.getLogger(__name__)


@dataclass
class EmailConfig:
    """邮件配置"""

    smtp_host: str
    smtp_port: int
    username: str
    password: str
    use_tls: bool = True
    timeout: int = 30


class EmailSender:
    """异步邮件发送器"""

    def __init__(self, config: Optional[EmailConfig] = None) -> None:
        """
        初始化邮件发送器

        Args:
            config: 邮件配置，如果为None则使用环境变量配置
        """
        if config is None:
            # 判断使用 SSL 还是 STARTTLS
            # 465 端口使用 SSL，587 端口使用 STARTTLS
            use_tls = settings.SMTP_PORT == 587
            config = EmailConfig(
                smtp_host=settings.SMTP_HOST,
                smtp_port=settings.SMTP_PORT,
                username=settings.SMTP_USER or "",
                password=settings.SMTP_PASSWORD or "",
                use_tls=use_tls,  # True=STARTTLS(587), False=SSL(465)
                timeout=30,
            )
        self.config = config

    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
    ) -> bool:
        """
        发送单封邮件

        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            html_content: HTML内容
            text_content: 纯文本内容（可选）

        Returns:
            是否发送成功
        """
        if not self.config.username or not self.config.password:
            logger.error("邮件配置不完整，请检查 SMTP_USER 和 SMTP_PASSWORD")
            return False

        try:
            # 创建邮件消息
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{settings.EMAIL_FROM_NAME} <{self.config.username}>"
            message["To"] = to_email

            # 添加纯文本内容
            if text_content:
                text_part = MIMEText(text_content, "plain", "utf-8")
                message.attach(text_part)

            # 添加 HTML 内容
            html_part = MIMEText(html_content, "html", "utf-8")
            message.attach(html_part)

            # 发送邮件
            # 587 端口使用 STARTTLS，465 端口使用 SSL
            if self.config.smtp_port == 465:
                # SSL 连接
                await aiosmtplib.send(
                    message,
                    hostname=self.config.smtp_host,
                    port=self.config.smtp_port,
                    username=self.config.username,
                    password=self.config.password,
                    use_tls=True,  # SSL
                    timeout=self.config.timeout,
                )
            else:
                # STARTTLS 连接 (587端口)
                await aiosmtplib.send(
                    message,
                    hostname=self.config.smtp_host,
                    port=self.config.smtp_port,
                    username=self.config.username,
                    password=self.config.password,
                    start_tls=True,  # STARTTLS
                    timeout=self.config.timeout,
                )

            logger.info(f"邮件发送成功: {to_email}")
            return True

        except Exception as e:
            logger.error(f"邮件发送失败 ({to_email}): {e}")
            return False

    async def send_with_retry(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
        max_retries: int = 3,
    ) -> bool:
        """
        带重试机制的邮件发送

        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            html_content: HTML内容
            text_content: 纯文本内容
            max_retries: 最大重试次数

        Returns:
            是否发送成功
        """
        for attempt in range(max_retries):
            success = await self.send_email(
                to_email=to_email,
                subject=subject,
                html_content=html_content,
                text_content=text_content,
            )

            if success:
                return True

            if attempt < max_retries - 1:
                import asyncio

                wait_time = 2**attempt  # 指数退避: 1s, 2s, 4s
                logger.warning(f"邮件发送失败，{wait_time}秒后重试 ({attempt + 1}/{max_retries})")
                await asyncio.sleep(wait_time)

        logger.error(f"邮件发送失败，已重试 {max_retries} 次: {to_email}")
        return False

    async def send_bulk(
        self,
        recipients: List[str],
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
        max_concurrent: int = 5,
    ) -> Dict[str, bool]:
        """
        批量发送邮件（带并发控制）

        Args:
            recipients: 收件人列表
            subject: 邮件主题
            html_content: HTML内容
            text_content: 纯文本内容
            max_concurrent: 最大并发数

        Returns:
            {邮箱: 是否成功}
        """
        import asyncio
        from asyncio import Semaphore

        semaphore = Semaphore(max_concurrent)
        results = {}

        async def send_with_semaphore(email: str) -> None:
            async with semaphore:
                success = await self.send_with_retry(
                    to_email=email,
                    subject=subject,
                    html_content=html_content,
                    text_content=text_content,
                )
                results[email] = success

        # 并发发送
        tasks = [send_with_semaphore(email) for email in recipients]
        await asyncio.gather(*tasks, return_exceptions=True)

        # 统计结果
        success_count = sum(results.values())
        logger.info(f"批量发送完成: 成功 {success_count}/{len(recipients)}")

        return results

    async def test_connection(self) -> bool:
        """
        测试 SMTP 连接

        Returns:
            连接是否成功
        """
        try:
            # 使用 send 测试连接，发一封测试邮件给自己
            from email.mime.text import MIMEText

            message = MIMEText("SMTP连接测试", "plain", "utf-8")
            message["Subject"] = "SMTP连接测试"
            message["From"] = self.config.username
            message["To"] = self.config.username

            # 587 端口使用 STARTTLS，465 端口使用 SSL
            if self.config.smtp_port == 465:
                await aiosmtplib.send(
                    message,
                    hostname=self.config.smtp_host,
                    port=self.config.smtp_port,
                    username=self.config.username,
                    password=self.config.password,
                    use_tls=True,
                    timeout=self.config.timeout,
                )
            else:
                await aiosmtplib.send(
                    message,
                    hostname=self.config.smtp_host,
                    port=self.config.smtp_port,
                    username=self.config.username,
                    password=self.config.password,
                    start_tls=True,
                    timeout=self.config.timeout,
                )
            logger.info("SMTP 连接测试成功")
            return True
        except Exception as e:
            logger.error(f"SMTP 连接测试失败: {e}")
            return False


# 默认邮件发送器实例
email_sender = EmailSender()

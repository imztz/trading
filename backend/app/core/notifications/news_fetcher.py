"""
新闻获取服务
从 AKShare 和东方财富获取股票相关新闻
"""

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional

import akshare as ak
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class NewsItem:
    """新闻条目"""

    title: str
    content: str = ""
    source: str = ""
    url: str = ""
    publish_time: Optional[datetime] = None
    news_type: str = "news"  # news/announcement/research
    sentiment: str = "neutral"  # positive/negative/neutral


class NewsFetcher:
    """新闻获取器"""

    def __init__(self) -> None:
        self.cache: dict[str, tuple[datetime, list[NewsItem]]] = {}  # 简单内存缓存
        self.cache_ttl = 3600  # 缓存1小时

    async def get_stock_news(
        self,
        code: str,
        limit: int = 5,
        days: int = 3,
    ) -> List[NewsItem]:
        """
        获取股票相关新闻

        Args:
            code: 股票代码
            limit: 返回条数
            days: 几天内的新闻

        Returns:
            新闻列表
        """
        # 检查缓存
        cache_key = f"{code}_{limit}_{days}"
        if cache_key in self.cache:
            cached_time, cached_data = self.cache[cache_key]
            if datetime.now() - cached_time < timedelta(seconds=self.cache_ttl):
                logger.debug(f"使用缓存的新闻数据: {code}")
                return cached_data

        try:
            # 从 AKShare 获取新闻
            news_list = self._fetch_from_akshare(code, limit)

            # 过滤时间
            if days > 0:
                cutoff_date = datetime.now() - timedelta(days=days)
                news_list = [
                    news
                    for news in news_list
                    if news.publish_time is None or news.publish_time > cutoff_date
                ]

            # 限制条数
            news_list = news_list[:limit]

            # 存入缓存
            self.cache[cache_key] = (datetime.now(), news_list)

            logger.info(f"获取到 {len(news_list)} 条新闻: {code}")
            return news_list

        except Exception as e:
            logger.error(f"获取新闻失败 {code}: {e}")
            return []

    def _fetch_from_akshare(self, code: str, limit: int) -> List[NewsItem]:
        """
        从 AKShare 获取新闻
        """
        try:
            # 使用 AKShare 获取东方财富个股新闻
            df = ak.stock_news_em(symbol=code)

            if df.empty:
                return []

            news_list = []
            for _, row in df.head(limit * 2).iterrows():  # 多获取一些用于过滤
                # 解析发布时间
                publish_time = None
                if "发布时间" in row:
                    try:
                        publish_time = pd.to_datetime(row["发布时间"])
                    except Exception:
                        pass

                # 获取新闻链接（处理不同版本的AKShare字段名）
                news_url = str(row.get("新闻链接", "") or row.get("链接", ""))

                news = NewsItem(
                    title=str(row.get("新闻标题", "") or row.get("标题", "")),
                    content=str(row.get("新闻内容", "") or row.get("内容", ""))[:200],
                    source=str(row.get("文章来源", "") or row.get("来源", "东方财富")),
                    url=news_url,
                    publish_time=publish_time,
                    news_type="news",
                )
                news_list.append(news)

            return news_list

        except Exception as e:
            logger.error(f"AKShare 获取新闻失败 {code}: {e}")
            return []

    async def get_hot_news(self, limit: int = 10) -> List[NewsItem]:
        """
        获取市场热点新闻

        Args:
            limit: 返回条数

        Returns:
            热点新闻列表
        """
        try:
            # 获取财经要闻
            df = ak.stock_zgzq_em()

            if df.empty:
                return []

            news_list = []
            for _, row in df.head(limit).iterrows():
                news = NewsItem(
                    title=str(row.get("标题", "")),
                    source=str(row.get("来源", "证券时报")),
                    url=str(row.get("链接", "")),
                    news_type="news",
                )
                news_list.append(news)

            return news_list

        except Exception as e:
            logger.error(f"获取热点新闻失败: {e}")
            return []

    def clear_cache(self, code: Optional[str] = None) -> None:
        """
        清除缓存

        Args:
            code: 股票代码，如果为None则清除所有缓存
        """
        if code is None:
            self.cache.clear()
            logger.info("清除所有新闻缓存")
        else:
            # 清除指定股票的缓存
            keys_to_remove = [k for k in self.cache.keys() if k.startswith(f"{code}_")]
            for key in keys_to_remove:
                del self.cache[key]
            logger.info(f"清除 {code} 的新闻缓存")


# 默认新闻获取器实例
news_fetcher = NewsFetcher()

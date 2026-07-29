"""AKShare 数据供应商实现."""

import logging
from datetime import date, datetime, timedelta
from typing import Any, List, Optional

import akshare as ak
import pandas as pd
from app.core.data.exceptions import DataUnavailableError
from app.core.data.vendors.base import BaseDataVendor

logger = logging.getLogger(__name__)


class AKShareVendor(BaseDataVendor):
    """AKShare 数据供应商."""

    name = "akshare"

    def get_stock_list(self) -> pd.DataFrame:
        """获取A股股票列表."""
        try:
            sh_stocks = ak.stock_sh_a_spot_em()
            sh_stocks = sh_stocks[["代码", "名称"]]
            sh_stocks["exchange"] = "SH"

            sz_stocks = ak.stock_sz_a_spot_em()
            sz_stocks = sz_stocks[["代码", "名称"]]
            sz_stocks["exchange"] = "SZ"

            all_stocks = pd.concat([sh_stocks, sz_stocks], ignore_index=True)
            all_stocks.columns = ["code", "name", "exchange"]

            if all_stocks.empty:
                raise DataUnavailableError("无法获取A股股票列表")

            return all_stocks
        except DataUnavailableError:
            raise
        except Exception as e:
            logger.error(f"AKShare获取股票列表失败: {e}")
            raise DataUnavailableError(f"获取A股股票列表失败: {e}") from e

    def get_daily_data(
        self,
        code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 365,
    ) -> pd.DataFrame:
        """获取股票日K线数据."""
        try:
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                start = datetime.now() - timedelta(days=365)
                start_date = start.strftime("%Y%m%d")

            df = ak.stock_zh_a_hist(
                symbol=code,
                start_date=start_date.replace("-", ""),
                end_date=end_date.replace("-", ""),
                adjust="qfq",
            )

            if df.empty:
                raise DataUnavailableError(f"无法获取股票 {code} 的日K线数据")

            # 将 AKShare 中文列名统一映射为英文列名，避免 AKShare 版本升级导致列数变化。
            column_mapping = {
                "日期": "date",
                "开盘": "open",
                "收盘": "close",
                "最高": "high",
                "最低": "low",
                "成交量": "volume",
                "成交额": "amount",
                "振幅": "amplitude",
                "涨跌幅": "change_percent",
                "涨跌额": "change_amount",
                "换手率": "turnover_rate",
            }
            # 按位置兜底：如果列名不是中文，则使用固定顺序
            expected_columns = [
                "date",
                "open",
                "close",
                "high",
                "low",
                "volume",
                "amount",
                "amplitude",
                "change_percent",
                "change_amount",
                "turnover_rate",
            ]
            if set(column_mapping.keys()).issubset(set(df.columns)):
                df = df.rename(columns=column_mapping)
            elif len(df.columns) == len(expected_columns):
                df.columns = expected_columns
            else:
                # 列数不匹配时保留原始列名并记录，避免直接抛异常
                logger.warning(
                    f"AKShare 返回 {len(df.columns)} 列，与预期 {len(expected_columns)} 列不一致，"
                    f"保留原始列名: {list(df.columns)}"
                )

            # 确保核心列存在
            required_cols = ["date", "open", "high", "low", "close", "volume"]
            missing = [c for c in required_cols if c not in df.columns]
            if missing:
                raise DataUnavailableError(f"获取股票 {code} 日K线数据缺少必要列: {missing}")

            return df
        except DataUnavailableError:
            raise
        except Exception as e:
            logger.error(f"AKShare获取日K线失败 {code}: {e}")
            raise DataUnavailableError(f"获取股票 {code} 日K线数据失败: {e}") from e

    def get_realtime_quote(self, code: str) -> Optional[dict[str, Any]]:
        """获取股票实时行情."""
        try:
            df = ak.stock_zh_a_spot_em()
            stock = df[df["代码"] == code]

            if stock.empty:
                raise DataUnavailableError(f"无法获取股票 {code} 的实时行情")

            row = stock.iloc[0]
            return {
                "code": code,
                "name": row["名称"],
                "price": float(row["最新价"]) if pd.notna(row["最新价"]) else None,
                "change_percent": float(row["涨跌幅"]) if pd.notna(row["涨跌幅"]) else None,
                "volume": int(row["成交量"]) if pd.notna(row["成交量"]) else None,
                "amount": float(row["成交额"]) if pd.notna(row["成交额"]) else None,
            }
        except DataUnavailableError:
            raise
        except Exception as e:
            logger.error(f"AKShare获取实时行情失败 {code}: {e}")
            raise DataUnavailableError(f"获取股票 {code} 实时行情失败: {e}") from e

    def get_stock_news(self, code: str, limit: int = 5) -> List[dict[str, Any]]:
        """获取股票相关新闻."""
        try:
            df = ak.stock_news_em(symbol=code)

            if df.empty:
                raise DataUnavailableError(f"无法获取股票 {code} 的新闻")

            df = df.head(limit)

            news_list = []
            for _, row in df.iterrows():
                news_list.append(
                    {
                        "title": row["标题"],
                        "content": row.get("内容", ""),
                        "source": row.get("来源", ""),
                        "url": row.get("链接", ""),
                        "publish_time": row.get("发布时间", ""),
                    }
                )

            return news_list
        except DataUnavailableError:
            raise
        except Exception as e:
            logger.error(f"AKShare获取新闻失败 {code}: {e}")
            raise DataUnavailableError(f"获取股票 {code} 新闻失败: {e}") from e

    def get_fundamentals(self, code: str) -> dict[str, Any]:
        """获取股票基本面数据.

        从AKShare实时行情中获取PE/PB，从财务指标中获取ROE等。
        """
        try:
            df = ak.stock_zh_a_spot_em()
            stock = df[df["代码"] == code]

            if stock.empty:
                raise DataUnavailableError(f"无法获取股票 {code} 的基本面数据")

            row = stock.iloc[0]

            def _to_float(value: object) -> Optional[float]:
                if pd.isna(value):
                    return None
                try:
                    return float(value)  # type: ignore[arg-type]
                except (ValueError, TypeError):
                    return None

            return {
                "code": code,
                "name": row.get("名称", ""),
                "pe_ttm": _to_float(row.get("市盈率-动态")),
                "pb": _to_float(row.get("市净率")),
                "total_market_value": _to_float(row.get("总市值")),
                "circulating_market_value": _to_float(row.get("流通市值")),
                "turnover_rate": _to_float(row.get("换手率")),
            }
        except DataUnavailableError:
            raise
        except Exception as e:
            logger.error(f"AKShare获取基本面失败 {code}: {e}")
            raise DataUnavailableError(f"获取股票 {code} 基本面数据失败: {e}") from e

    def is_trading_day(self, check_date: Optional[date] = None) -> bool:
        """判断是否为交易日."""
        if check_date is None:
            check_date = date.today()

        try:
            df = ak.tool_trade_date_hist_sina()
            df["trade_date"] = pd.to_datetime(df["trade_date"]).dt.date
            return check_date in df["trade_date"].values
        except Exception as e:
            logger.error(f"AKShare判断交易日失败: {e}")
            return check_date.weekday() < 5

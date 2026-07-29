"""决策记忆与反思."""

import logging
from datetime import date, datetime, timedelta
from typing import Any, List, Optional

from app.models.ai_analysis_history import AIAnalysisHistory
from app.models.stock import StockDailyData
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


class DecisionMemory:
    """决策记忆."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_decision(
        self,
        stock_code: str,
        analysis_date: date,
        final_rating: str,
        entry_price: Optional[float],
        stop_loss: Optional[float],
        target_price: Optional[float],
        time_horizon: Optional[str],
        full_report: dict[str, Any],
    ) -> AIAnalysisHistory:
        """记录投资决策."""
        history = AIAnalysisHistory(
            stock_code=stock_code,
            analysis_date=analysis_date,
            final_rating=final_rating,
            entry_price=entry_price,
            stop_loss=stop_loss,
            target_price=target_price,
            time_horizon=time_horizon,
            full_report=full_report,
        )
        self.db.add(history)
        await self.db.commit()
        return history

    async def get_recent_history(
        self,
        stock_code: str,
        limit: int = 5,
    ) -> List[AIAnalysisHistory]:
        """获取同股票最近的历史决策."""
        query = (
            select(AIAnalysisHistory)
            .where(AIAnalysisHistory.stock_code == stock_code)
            .order_by(AIAnalysisHistory.analysis_date.desc())
            .limit(limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_cross_stock_lessons(
        self,
        stock_code: str,
        limit: int = 3,
    ) -> List[AIAnalysisHistory]:
        """获取其他股票的经验教训."""
        query = (
            select(AIAnalysisHistory)
            .where(AIAnalysisHistory.stock_code != stock_code)
            .where(AIAnalysisHistory.reflection.isnot(None))
            .order_by(AIAnalysisHistory.reflected_at.desc())
            .limit(limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def reflect_on_decision(
        self,
        history: AIAnalysisHistory,
    ) -> Optional[AIAnalysisHistory]:
        """对历史决策进行反思.

        根据建议的时间范围，计算实际收益率并生成反思。
        """
        if history.actual_return is not None:
            return history

        days = self._parse_time_horizon(history.time_horizon)
        target_date = history.analysis_date + timedelta(days=days)

        if date.today() < target_date:
            return None

        actual_return = await self._calculate_actual_return(
            history.stock_code,
            history.analysis_date,
            target_date,
        )

        reflection = self._generate_reflection(history, actual_return)
        history.actual_return = actual_return
        history.reflection = reflection
        history.reflected_at = datetime.utcnow()

        await self.db.commit()
        return history

    def _parse_time_horizon(self, time_horizon: Optional[str]) -> int:
        """解析时间范围为天数."""
        if not time_horizon:
            return 30
        if time_horizon == "短期":
            return 30
        elif time_horizon == "中期":
            return 90
        elif time_horizon == "长期":
            return 365
        return 30

    async def _calculate_actual_return(
        self,
        stock_code: str,
        start_date: date,
        end_date: date,
    ) -> Optional[float]:
        """计算实际收益率."""
        start_query = (
            select(StockDailyData)
            .where(StockDailyData.stock_code == stock_code)
            .where(StockDailyData.trade_date >= start_date)
            .order_by(StockDailyData.trade_date.asc())
            .limit(1)
        )
        end_query = (
            select(StockDailyData)
            .where(StockDailyData.stock_code == stock_code)
            .where(StockDailyData.trade_date <= end_date)
            .order_by(StockDailyData.trade_date.desc())
            .limit(1)
        )

        start_result = await self.db.execute(start_query)
        end_result = await self.db.execute(end_query)
        start_data = start_result.scalar_one_or_none()
        end_data = end_result.scalar_one_or_none()

        if not start_data or not end_data or not start_data.close_price or not end_data.close_price:
            return None

        start_price = float(start_data.close_price)
        end_price = float(end_data.close_price)
        if start_price == 0:
            return None

        return round((end_price - start_price) / start_price * 100, 2)

    def _generate_reflection(
        self,
        history: AIAnalysisHistory,
        actual_return: Optional[float],
    ) -> str:
        """生成反思文本."""
        if actual_return is None:
            return "无法计算实际收益，无法生成反思。"

        rating = history.final_rating
        if rating in ["买入", "强烈买入"]:
            if actual_return > 10:
                return f"建议买入后上涨 {actual_return}%，判断准确。"
            elif actual_return > 0:
                return f"建议买入后小幅上涨 {actual_return}%，基本正确。"
            else:
                return f"建议买入后下跌 {actual_return}%，判断失误，需复盘入场时机。"
        elif rating in ["卖出", "强烈卖出"]:
            if actual_return < -10:
                return f"建议卖出后下跌 {actual_return}%，判断准确。"
            elif actual_return < 0:
                return f"建议卖出后小幅下跌 {actual_return}%，基本正确。"
            else:
                return f"建议卖出后上涨 {actual_return}%，判断失误。"
        else:
            return f"建议观望，期间实际收益 {actual_return}%。"

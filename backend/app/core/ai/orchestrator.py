"""多智能体分析编排器."""

import asyncio
import logging
from typing import Any, Optional

from app.core.ai.agents.bear_researcher import BearResearcher
from app.core.ai.agents.bull_researcher import BullResearcher
from app.core.ai.agents.fundamentals_analyst import FundamentalsAnalyst
from app.core.ai.agents.news_analyst import NewsAnalyst
from app.core.ai.agents.portfolio_manager import PortfolioManager
from app.core.ai.agents.research_manager import ResearchManager
from app.core.ai.agents.risk_mgmt.aggressive_analyst import AggressiveAnalyst
from app.core.ai.agents.risk_mgmt.conservative_analyst import ConservativeAnalyst
from app.core.ai.agents.risk_mgmt.neutral_analyst import NeutralAnalyst
from app.core.ai.agents.sentiment_analyst import SentimentAnalyst
from app.core.ai.agents.technical_analyst import TechnicalAnalyst
from app.core.ai.agents.trader import Trader
from app.core.ai.memory import DecisionMemory
from app.core.ai.state import AgentState
from app.core.data.interface import data_vendor_router
from app.core.notifications.news_fetcher import NewsFetcher
from app.models.stock import Stock, StockDailyData
from app.services.analysis_service import AnalysisService
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


class MultiAgentOrchestrator:
    """多智能体分析编排器."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.news_fetcher = NewsFetcher()
        self.analysis_service = AnalysisService(db)

    async def run_full_analysis(self, code: str) -> AgentState:
        """运行完整多智能体分析."""
        state = await self._init_state(code)
        if not state:
            return AgentState(
                stock_code=code,
                stock_name=code,
                current_price=0,
                change_percent=0,
                status="failed",
                errors=["无法初始化分析状态"],
            )

        state.status = "running"

        # 1. 分析师团队（并行）
        state.current_step = "分析师团队"
        await self._run_analyst_team(state)

        # 2. 研究团队（多空辩论）
        state.current_step = "研究团队"
        await self._run_research_team(state)

        # 3. 风险管理团队
        state.current_step = "风险管理团队"
        await self._run_risk_team(state)

        # 4. 交易与投资组合管理
        state.current_step = "投资组合经理"
        await self._run_portfolio_manager(state)

        # 5. 保存决策历史
        await self._save_decision_history(state)

        state.status = "completed"
        state.current_step = ""
        return state

    async def _init_state(self, code: str) -> Optional[AgentState]:
        """初始化分析状态."""
        from sqlalchemy import select

        stock_result = await self.db.execute(select(Stock).where(Stock.code == code))
        stock = stock_result.scalar_one_or_none()
        if not stock:
            return None

        price_result = await self.db.execute(
            select(StockDailyData)
            .where(StockDailyData.stock_code == code)
            .order_by(StockDailyData.trade_date.desc())
        )
        latest = price_result.scalar_one_or_none()

        current_price = float(latest.close_price) if latest and latest.close_price else 0
        change_percent = float(latest.change_percent) if latest and latest.change_percent else 0

        return AgentState(
            stock_code=code,
            stock_name=stock.name,
            current_price=current_price,
            change_percent=change_percent,
        )

    async def _run_analyst_team(self, state: AgentState) -> None:
        """运行分析师团队."""
        code = state.stock_code

        # 获取指标和趋势
        indicators = await self.analysis_service._get_indicator_result(code)
        trend = await self.analysis_service.get_trend_analysis(code)
        trend_data: dict[str, Any] = trend.trends.model_dump() if trend else {}

        # 获取新闻
        news = await self._fetch_news(code)

        # 获取基本面
        fundamentals = await self._fetch_fundamentals(code)

        # 并行运行分析师
        technical_analyst = TechnicalAnalyst()
        fundamentals_analyst = FundamentalsAnalyst()
        sentiment_analyst = SentimentAnalyst()
        news_analyst = NewsAnalyst()

        results = await asyncio.gather(
            self._safe_run(
                technical_analyst.analyze(
                    state.stock_code,
                    state.stock_name,
                    state.current_price,
                    state.change_percent,
                    indicators,
                    trend_data,
                ),
                "技术面分析师",
                state,
            ),
            self._safe_run(
                fundamentals_analyst.analyze(state.stock_code, state.stock_name, fundamentals),
                "基本面分析师",
                state,
            ),
            self._safe_run(
                sentiment_analyst.analyze(state.stock_code, state.stock_name, news),
                "情绪分析师",
                state,
            ),
            self._safe_run(
                news_analyst.analyze(state.stock_code, state.stock_name, news),
                "新闻分析师",
                state,
            ),
        )

        tech_result, fund_result, sent_result, news_result = results

        if isinstance(tech_result, Exception):
            state.errors.append(f"技术面分析师失败: {tech_result}")
            tech_result = TechnicalAnalyst()._fallback_analysis(indicators, trend_data)
        if isinstance(fund_result, Exception):
            state.errors.append(f"基本面分析师失败: {fund_result}")
            fund_result = FundamentalsAnalyst()._fallback_analysis(fundamentals)
        if isinstance(sent_result, Exception):
            state.errors.append(f"情绪分析师失败: {sent_result}")
            sent_result = SentimentAnalyst()._fallback_analysis(news)
        if isinstance(news_result, Exception):
            state.errors.append(f"新闻分析师失败: {news_result}")
            news_result = NewsAnalyst()._fallback_analysis(news)

        state.technical_report = tech_result
        state.fundamental_report = fund_result
        state.sentiment_report = sent_result
        state.news_report = news_result

    async def _run_research_team(self, state: AgentState) -> None:
        """运行研究团队."""
        if not state.technical_report:
            return

        tech_dict = state.technical_report.model_dump()
        fund_dict = state.fundamental_report or {}
        sent_dict = state.sentiment_report or {}
        news_dict = state.news_report or {}

        bull = BullResearcher()
        bear = BearResearcher()
        manager = ResearchManager()

        bull_task = bull.analyze(
            state.stock_code,
            state.stock_name,
            tech_dict,
            fund_dict,
            sent_dict,
            news_dict,
        )
        bear_task = bear.analyze(
            state.stock_code,
            state.stock_name,
            tech_dict,
            fund_dict,
            sent_dict,
            news_dict,
        )

        bull_result, bear_result = await asyncio.gather(
            self._safe_run(bull_task, "牛市研究员", state),
            self._safe_run(bear_task, "熊市研究员", state),
        )

        if isinstance(bull_result, Exception):
            state.errors.append(f"牛市研究员失败: {bull_result}")
            bull_result = bull._fallback_analysis(tech_dict, fund_dict)
        if isinstance(bear_result, Exception):
            state.errors.append(f"熊市研究员失败: {bear_result}")
            bear_result = bear._fallback_analysis(fund_dict)

        state.bull_case = bull_result
        state.bear_case = bear_result

        research_plan = await manager.synthesize(
            state.stock_code,
            state.stock_name,
            state.current_price,
            tech_dict,
            fund_dict,
            sent_dict,
            news_dict,
            bull_result,
            bear_result,
        )
        state.research_plan = research_plan

    async def _run_risk_team(self, state: AgentState) -> None:
        """运行风险管理团队."""
        if not state.technical_report or not state.research_plan:
            return

        tech_dict = state.technical_report.model_dump()
        research_dict = state.research_plan.model_dump()
        fund_dict = state.fundamental_report or {}

        aggressive = AggressiveAnalyst()
        conservative = ConservativeAnalyst()
        neutral = NeutralAnalyst()

        aggressive_task = aggressive.analyze(
            state.stock_code,
            state.stock_name,
            state.current_price,
            research_dict,
            tech_dict,
        )
        conservative_task = conservative.analyze(
            state.stock_code,
            state.stock_name,
            state.current_price,
            research_dict,
            tech_dict,
            fund_dict,
        )

        agg_result, cons_result = await asyncio.gather(
            self._safe_run(aggressive_task, "激进风险分析师", state),
            self._safe_run(conservative_task, "保守风险分析师", state),
        )

        if isinstance(agg_result, Exception):
            state.errors.append(f"激进风险分析师失败: {agg_result}")
            agg_result = "激进视角：关注上行空间。"
        if isinstance(cons_result, Exception):
            state.errors.append(f"保守风险分析师失败: {cons_result}")
            cons_result = "保守视角：注意控制仓位。"

        risk_assessment = await neutral.analyze(
            state.stock_code,
            state.stock_name,
            state.current_price,
            agg_result,
            cons_result,
            tech_dict,
        )
        state.risk_assessment = risk_assessment

    async def _run_portfolio_manager(self, state: AgentState) -> None:
        """运行投资组合经理."""
        if not state.research_plan:
            return

        research_dict = state.research_plan.model_dump()
        risk_dict = state.risk_assessment.model_dump() if state.risk_assessment else {}

        memory = DecisionMemory(self.db)
        history_notes = await self._build_history_notes(memory, state.stock_code)

        trader = Trader()
        portfolio_manager = PortfolioManager()

        trader_proposal = await trader.propose(
            state.stock_code,
            state.stock_name,
            state.current_price,
            research_dict,
            risk_dict,
        )
        state.trader_proposal = trader_proposal

        decision = await portfolio_manager.decide(
            state.stock_code,
            state.stock_name,
            state.current_price,
            research_dict,
            risk_dict,
            trader_proposal,
            history_notes=history_notes,
        )
        state.portfolio_decision = decision

    async def _build_history_notes(self, memory: DecisionMemory, code: str) -> str:
        """构建历史经验提示文本."""
        notes = []

        same_code_history = await memory.get_recent_history(code, limit=5)
        for h in same_code_history:
            notes.append(
                f"{h.analysis_date} 评级 {h.final_rating}，"
                f"实际收益 {h.actual_return}%: {h.reflection or '待反思'}"
            )

        cross_lessons = await memory.get_cross_stock_lessons(code, limit=3)
        for h in cross_lessons:
            notes.append(f"其他股票经验: {h.reflection}")

        return "\n".join(notes)

    async def _fetch_news(self, code: str) -> list[dict[str, Any]]:
        """获取新闻."""
        try:
            news_items = await self.news_fetcher.get_stock_news(code, limit=10)
            return [
                {
                    "title": item.title,
                    "content": item.content,
                    "source": item.source,
                    "url": item.url,
                    "publish_time": item.publish_time,
                }
                for item in news_items
            ]
        except Exception as e:
            logger.warning(f"获取新闻失败 {code}: {e}")
            return []

    async def _fetch_fundamentals(self, code: str) -> dict[str, Any]:
        """获取基本面数据."""
        try:
            return data_vendor_router.get_fundamentals(code)
        except Exception as e:
            logger.warning(f"获取基本面失败 {code}: {e}")
            return {"code": code}

    async def _save_decision_history(self, state: AgentState) -> None:
        """保存完整决策历史."""
        if not state.portfolio_decision:
            return

        try:
            from datetime import date

            decision = state.portfolio_decision
            key_levels = decision.key_levels.model_dump() if decision.key_levels else {}

            memory = DecisionMemory(self.db)
            await memory.record_decision(
                stock_code=state.stock_code,
                analysis_date=date.today(),
                final_rating=decision.rating,
                entry_price=state.current_price,
                stop_loss=key_levels.get("support"),
                target_price=key_levels.get("resistance"),
                time_horizon=decision.time_horizon,
                full_report={
                    "technical_report": state.technical_report.model_dump()
                    if state.technical_report
                    else None,
                    "fundamental_report": state.fundamental_report,
                    "sentiment_report": state.sentiment_report,
                    "news_report": state.news_report,
                    "bull_case": state.bull_case,
                    "bear_case": state.bear_case,
                    "research_plan": state.research_plan.model_dump()
                    if state.research_plan
                    else None,
                    "risk_assessment": state.risk_assessment.model_dump()
                    if state.risk_assessment
                    else None,
                    "trader_proposal": state.trader_proposal,
                    "portfolio_decision": decision.model_dump(),
                },
            )
        except Exception as e:
            logger.error(f"保存决策历史失败 {state.stock_code}: {e}")
            state.errors.append(f"保存决策历史失败: {e}")

    async def _safe_run(self, coro: Any, agent_name: str, state: AgentState) -> Any:
        """安全运行智能体，捕获异常并返回异常对象."""
        try:
            return await coro
        except Exception as e:
            logger.error(f"{agent_name} 运行失败: {e}")
            state.errors.append(f"{agent_name}: {e}")
            return e

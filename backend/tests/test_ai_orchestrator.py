"""多智能体编排测试."""

from unittest.mock import MagicMock

import pytest
from app.core.ai.orchestrator import MultiAgentOrchestrator
from app.core.ai.state import AgentState
from sqlalchemy.ext.asyncio import AsyncSession


class TestMultiAgentOrchestrator:
    """测试多智能体编排器."""

    @pytest.fixture
    def mock_db(self) -> AsyncSession:
        """创建mock数据库会话."""
        return MagicMock(spec=AsyncSession)

    def test_orchestrator_creation(self, mock_db: AsyncSession) -> None:
        """测试编排器创建."""
        orchestrator = MultiAgentOrchestrator(mock_db)
        assert orchestrator.db is mock_db

    def test_agent_state_creation(self) -> None:
        """测试状态对象创建."""
        state = AgentState(
            stock_code="000001",
            stock_name="平安银行",
            current_price=10.5,
            change_percent=1.2,
        )
        assert state.stock_code == "000001"
        assert state.current_price == 10.5
        assert state.status == "pending"

"""AI schema 输出测试."""

import pytest
from app.core.ai.schemas import (
    AIAnalysisResult,
    InvestmentRecommendation,
    KeyLevels,
    RiskAssessment,
    TechnicalAnalysisReport,
)


class TestAIAnalysisResult:
    """测试 AIAnalysisResult."""

    def test_valid_creation(self) -> None:
        result = AIAnalysisResult(
            summary="技术面偏多",
            suggestion="关注",
            risk_warning="注意回调",
            key_levels=KeyLevels(support=10.0, resistance=12.0),
        )
        assert result.summary == "技术面偏多"
        assert result.suggestion == "关注"
        assert result.key_levels.support == 10.0

    def test_to_dict(self) -> None:
        result = AIAnalysisResult(
            summary="测试",
            key_levels=KeyLevels(support=10.0),
        )
        data = result.to_dict()
        assert data["summary"] == "测试"
        assert data["key_levels"]["support"] == 10.0


class TestTechnicalAnalysisReport:
    """测试 TechnicalAnalysisReport."""

    def test_valid_creation(self) -> None:
        report = TechnicalAnalysisReport(
            summary="趋势向上",
            trend="短期向上",
            signals=["MACD金叉", "KDJ超卖"],
            key_levels=KeyLevels(support=10.0, resistance=12.0),
        )
        assert report.summary == "趋势向上"
        assert len(report.signals) == 2


class TestInvestmentRecommendation:
    """测试 InvestmentRecommendation."""

    def test_rating_validation(self) -> None:
        rec = InvestmentRecommendation(rating="买入", confidence=80)
        assert rec.confidence == 80

    def test_confidence_out_of_range(self) -> None:
        with pytest.raises(ValueError):
            InvestmentRecommendation(confidence=150)


class TestRiskAssessment:
    """测试 RiskAssessment."""

    def test_valid_creation(self) -> None:
        risk = RiskAssessment(
            risk_level="中",
            risk_points=["估值偏高"],
            stop_loss_suggestion=9.5,
            position_suggestion="半仓",
        )
        assert risk.risk_level == "中"
        assert risk.stop_loss_suggestion == 9.5

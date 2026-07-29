"""AI分析结构化输出schema."""

from typing import Any, Optional

from pydantic import BaseModel, Field


class KeyLevels(BaseModel):
    """关键价位."""

    support: Optional[float] = Field(default=None, description="支撑位")
    resistance: Optional[float] = Field(default=None, description="压力位")


class TechnicalAnalysisReport(BaseModel):
    """技术面分析报告."""

    summary: str = Field(default="", description="技术面综述", max_length=200)
    trend: str = Field(default="", description="趋势判断", max_length=100)
    signals: list[str] = Field(default_factory=list, description="关键信号列表")
    key_levels: KeyLevels = Field(default_factory=KeyLevels, description="关键价位")


class RiskAssessment(BaseModel):
    """风险评估报告."""

    risk_level: str = Field(default="中", description="风险等级：低/中/高")
    risk_points: list[str] = Field(default_factory=list, description="主要风险点")
    stop_loss_suggestion: Optional[float] = Field(default=None, description="建议止损位")
    position_suggestion: str = Field(default="轻仓观望", description="仓位建议")


class InvestmentRecommendation(BaseModel):
    """投资建议."""

    rating: str = Field(default="观望", description="评级：强烈买入/买入/观望/卖出/强烈卖出")
    summary: str = Field(default="", description="综合综述", max_length=200)
    suggestion: str = Field(default="观望", description="操作建议", max_length=100)
    risk_warning: str = Field(default="", description="风险提示", max_length=200)
    key_levels: KeyLevels = Field(default_factory=KeyLevels, description="关键价位")
    time_horizon: str = Field(default="短期", description="时间范围：短期/中期/长期")
    confidence: int = Field(default=50, ge=0, le=100, description="置信度 0-100")


class AIAnalysisResult(BaseModel):
    """AI分析结果（兼容旧接口）."""

    summary: str = Field(default="", description="技术面综述")
    suggestion: str = Field(default="观望", description="操作建议")
    risk_warning: str = Field(default="", description="风险提示")
    key_levels: KeyLevels = Field(default_factory=KeyLevels, description="关键价位")

    def to_dict(self) -> dict[str, Any]:
        return {
            "summary": self.summary,
            "suggestion": self.suggestion,
            "risk_warning": self.risk_warning,
            "key_levels": self.key_levels.model_dump(),
        }

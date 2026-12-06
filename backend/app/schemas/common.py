from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

Severity = Literal["Low", "Medium", "High"]
TaskName = Literal["ecommerce", "medical", "quantum"]


class AnalysisRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    query: str = Field(min_length=10, max_length=12000, description="The question to analyze")


class DetailedBullet(BaseModel):
    model_config = ConfigDict(extra="forbid")
    heading: str = Field(min_length=3, max_length=100)
    explanation: str = Field(min_length=15, max_length=350)


class RiskItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(min_length=15, max_length=350)
    likelihood: Severity
    impact: Severity
    affected_operation: str = Field(min_length=3, max_length=160)


class MitigationItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    risk_title: str = Field(min_length=3, max_length=120)
    reduction_prevention: str = Field(min_length=10, max_length=350)
    technical_safeguards: str = Field(min_length=10, max_length=350)
    human_intervention: str = Field(min_length=10, max_length=350)

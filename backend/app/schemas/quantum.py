from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.schemas.common import DetailedBullet


class QuantumOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    introduction: str = Field(min_length=100, max_length=2500)
    low_criticality_feasibility: str = Field(min_length=60, max_length=1800)
    medium_criticality_feasibility: str = Field(min_length=60, max_length=1800)
    high_criticality_feasibility: str = Field(min_length=60, max_length=1800)
    ai_comparison_points: list[DetailedBullet] = Field(min_length=5, max_length=5)
    quantum_comparison_points: list[DetailedBullet] = Field(min_length=5, max_length=5)
    final_conclusion: str = Field(min_length=60, max_length=1500)

    @model_validator(mode="after")
    def comparison_headings_are_unique(self):
        ai = {point.heading.casefold() for point in self.ai_comparison_points}
        quantum = {point.heading.casefold() for point in self.quantum_comparison_points}
        if len(ai) != 5 or len(quantum) != 5:
            raise ValueError("Each comparison list must contain five unique headings.")
        return self

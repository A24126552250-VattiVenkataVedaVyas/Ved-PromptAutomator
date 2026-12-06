from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.schemas.common import DetailedBullet


class QuantumOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    introduction: str = Field(min_length=40, max_length=600)
    low_criticality_feasibility: str = Field(min_length=30, max_length=450)
    medium_criticality_feasibility: str = Field(min_length=30, max_length=450)
    high_criticality_feasibility: str = Field(min_length=30, max_length=450)
    ai_comparison_points: list[DetailedBullet] = Field(min_length=5, max_length=5)
    quantum_comparison_points: list[DetailedBullet] = Field(min_length=5, max_length=5)
    final_conclusion: str = Field(min_length=30, max_length=400)

    @model_validator(mode="after")
    def comparison_headings_are_unique(self):
        ai = {point.heading.casefold() for point in self.ai_comparison_points}
        quantum = {point.heading.casefold() for point in self.quantum_comparison_points}
        if len(ai) != 5 or len(quantum) != 5:
            raise ValueError("Each comparison list must contain five unique headings.")
        return self

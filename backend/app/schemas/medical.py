from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.schemas.common import DetailedBullet, RiskItem, MitigationItem


class MedicalOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    is_possible_and_safe: str = Field(min_length=100, max_length=2500)
    pros: list[DetailedBullet] = Field(min_length=5, max_length=5)
    cons: list[DetailedBullet] = Field(min_length=5, max_length=5)
    risks: list[RiskItem] = Field(min_length=3, max_length=3)
    mitigations: list[MitigationItem] = Field(min_length=3, max_length=3)
    final_conclusion: str = Field(min_length=60, max_length=1500)

    @model_validator(mode="after")
    def mitigations_match_risks(self):
        risk_titles = {r.title.casefold() for r in self.risks}
        mitigation_titles = {m.risk_title.casefold() for m in self.mitigations}
        if len(risk_titles) != 3 or len(mitigation_titles) != 3 or risk_titles != mitigation_titles:
            raise ValueError("Each of the three unique risks must have exactly one matching mitigation.")
        if len({p.heading.casefold() for p in self.pros}) != 5 or len({c.heading.casefold() for c in self.cons}) != 5:
            raise ValueError("Pros and cons must have unique headings.")
        return self

from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.schemas.common import RiskItem, MitigationItem


class EcommerceExample(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(min_length=30, max_length=1200)
    automation_level: str = Field(min_length=3, max_length=160)


class EcommerceOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    feasibility_analysis: str = Field(min_length=100, max_length=2500)
    examples: list[EcommerceExample] = Field(min_length=5, max_length=5)
    risks: list[RiskItem] = Field(min_length=3, max_length=3)
    mitigations: list[MitigationItem] = Field(min_length=3, max_length=3)
    final_conclusion: str = Field(min_length=60, max_length=1500)

    @model_validator(mode="after")
    def mitigations_match_risks(self):
        risk_titles = {risk.title.casefold() for risk in self.risks}
        mitigation_titles = {item.risk_title.casefold() for item in self.mitigations}
        example_titles = {item.title.casefold() for item in self.examples}
        if len(risk_titles) != 3 or len(mitigation_titles) != 3 or risk_titles != mitigation_titles:
            raise ValueError("Each of the three unique risks must have exactly one matching mitigation.")
        if len(example_titles) != 5:
            raise ValueError("The five automation examples must have unique titles.")
        return self

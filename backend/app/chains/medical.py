from app.chains.base import BaseAnalysisChain
from app.prompts.templates import medical_prompt
from app.schemas.medical import MedicalOutput


class MedicalChain(BaseAnalysisChain[MedicalOutput]):
    def __init__(self, llm=None):
        super().__init__(medical_prompt(), MedicalOutput, llm)

from app.chains.base import BaseAnalysisChain
from app.prompts.templates import quantum_prompt
from app.schemas.quantum import QuantumOutput


class QuantumChain(BaseAnalysisChain[QuantumOutput]):
    def __init__(self, llm=None):
        super().__init__(quantum_prompt(), QuantumOutput, llm)

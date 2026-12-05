from app.chains.base import BaseAnalysisChain
from app.prompts.templates import ecommerce_prompt
from app.schemas.ecommerce import EcommerceOutput


class EcommerceChain(BaseAnalysisChain[EcommerceOutput]):
    def __init__(self, llm=None):
        super().__init__(ecommerce_prompt(), EcommerceOutput, llm)

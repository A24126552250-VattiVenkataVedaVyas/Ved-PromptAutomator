import json
from typing import Any, Generic, TypeVar
from pydantic import BaseModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from app.core.exceptions import ModelExecutionError
from app.core.security import validate_query
from app.config import get_settings

T = TypeVar("T", bound=BaseModel)


class BaseAnalysisChain(Generic[T]):
    def __init__(self, prompt: ChatPromptTemplate, schema: type[T], llm: Runnable | None = None):
        self.prompt = prompt
        self.schema = schema
        if llm is None:
            from app.services.llm_factory import build_structured_model
            llm = build_structured_model(schema)
        self.pipeline = prompt | llm

    def run(self, raw_query: str) -> T:
        clean = validate_query(raw_query, get_settings().max_query_length)
        try:
            # JSON serialization prevents user-supplied delimiter text from escaping a prompt wrapper.
            result: Any = self.pipeline.invoke({"query": json.dumps(clean, ensure_ascii=False)})
            return result if isinstance(result, self.schema) else self.schema.model_validate(result)
        except Exception as exc:
            raise ModelExecutionError("The analysis could not be completed. Please retry shortly.") from exc

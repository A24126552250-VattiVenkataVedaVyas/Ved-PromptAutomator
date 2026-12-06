"""Shared LCEL pipeline: ChatPromptTemplate | structured-output model, validated by Pydantic."""
import asyncio
import json
import logging
from typing import Any, Generic, TypeVar

from langchain_core.exceptions import OutputParserException
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from pydantic import BaseModel, ValidationError

from app.config import get_settings
from app.core.exceptions import ModelExecutionError, ModelTimeoutError
from app.core.security import validate_query

T = TypeVar("T", bound=BaseModel)
logger = logging.getLogger("promptguard.chain")

# Malformed model output is worth one more attempt; provider/runtime errors are not.
_RETRYABLE_OUTPUT_ERRORS = (ValidationError, OutputParserException)
_FAILURE_MESSAGE = "The analysis could not be completed. Please retry shortly."


class BaseAnalysisChain(Generic[T]):
    max_output_attempts = 2

    def __init__(self, prompt: ChatPromptTemplate, schema: type[T], llm: Runnable | None = None):
        self.prompt = prompt
        self.schema = schema
        if llm is None:
            from app.services.llm_factory import build_structured_model

            llm = build_structured_model(schema)
        self.pipeline = prompt | llm

    def _inputs(self, raw_query: str) -> dict[str, str]:
        clean = validate_query(raw_query, get_settings().max_query_length)
        # JSON serialization prevents user-supplied delimiter text from escaping the prompt wrapper.
        return {"query": json.dumps(clean, ensure_ascii=False)}

    def _coerce(self, result: Any) -> T:
        return result if isinstance(result, self.schema) else self.schema.model_validate(result)

    def run(self, raw_query: str) -> T:
        inputs = self._inputs(raw_query)
        last_error: Exception | None = None
        for attempt in range(1, self.max_output_attempts + 1):
            try:
                return self._coerce(self.pipeline.invoke(inputs))
            except _RETRYABLE_OUTPUT_ERRORS as exc:
                last_error = exc
                logger.warning("Invalid model output (attempt %d): %s", attempt, type(exc).__name__)
            except Exception as exc:
                logger.exception("Model pipeline failed: %s", type(exc).__name__)
                raise ModelExecutionError(_FAILURE_MESSAGE) from exc
        raise ModelExecutionError(_FAILURE_MESSAGE) from last_error

    async def arun(self, raw_query: str) -> T:
        inputs = self._inputs(raw_query)
        budget = get_settings().overall_timeout_seconds
        last_error: Exception | None = None
        try:
            async with asyncio.timeout(budget):
                for attempt in range(1, self.max_output_attempts + 1):
                    try:
                        return self._coerce(await self.pipeline.ainvoke(inputs))
                    except _RETRYABLE_OUTPUT_ERRORS as exc:
                        last_error = exc
                        logger.warning("Invalid model output (attempt %d): %s", attempt, type(exc).__name__)
        except TimeoutError as exc:
            logger.error("Model pipeline exceeded the %ss time budget.", budget)
            raise ModelTimeoutError("The analysis took too long. Please retry shortly.") from exc
        except ModelExecutionError:
            raise
        except Exception as exc:
            logger.exception("Model pipeline failed: %s", type(exc).__name__)
            raise ModelExecutionError(_FAILURE_MESSAGE) from exc
        raise ModelExecutionError(_FAILURE_MESSAGE) from last_error

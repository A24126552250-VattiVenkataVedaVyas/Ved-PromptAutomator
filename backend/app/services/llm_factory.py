"""Builds Gemini chat models with structured output, retry and an optional distinct fallback model."""
from functools import lru_cache
from typing import Type, TypeVar

from google.api_core.exceptions import DeadlineExceeded, InternalServerError, ResourceExhausted, ServiceUnavailable
from langchain_core.runnables import Runnable
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel

from app.config import get_settings
from app.core.exceptions import ModelConfigurationError

T = TypeVar("T", bound=BaseModel)

_TRANSIENT_ERRORS = (
    TimeoutError,
    ConnectionError,
    DeadlineExceeded,
    InternalServerError,
    ResourceExhausted,
    ServiceUnavailable,
)


@lru_cache(maxsize=4)
def _model(model_name: str, timeout: int) -> ChatGoogleGenerativeAI:
    # The key is read here (not passed as an argument) so it never appears in cache keys or logs.
    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=get_settings().gemini_api_key.get_secret_value().strip(),
        timeout=timeout,
        max_retries=0,
    )


def build_structured_model(schema: Type[T]) -> Runnable:
    settings = get_settings()
    key = settings.gemini_api_key.get_secret_value().strip()
    if not key or key.lower().startswith("replace_"):
        raise ModelConfigurationError("Gemini is not configured. Add GEMINI_API_KEY to backend/.env.")
    timeout = settings.request_timeout_seconds
    chain = (
        _model(settings.gemini_model, timeout)
        .with_structured_output(schema)
        .with_retry(
            retry_if_exception_type=_TRANSIENT_ERRORS,
            stop_after_attempt=2,
            wait_exponential_jitter=True,
        )
    )
    fallback_name = settings.fallback_model
    if fallback_name and fallback_name != settings.gemini_model:
        chain = chain.with_fallbacks([_model(fallback_name, timeout).with_structured_output(schema)])
    return chain

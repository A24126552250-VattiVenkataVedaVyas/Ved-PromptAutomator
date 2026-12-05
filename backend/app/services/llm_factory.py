from functools import lru_cache
from typing import TypeVar, Type
from pydantic import BaseModel
from langchain_core.runnables import Runnable
from langchain_google_genai import ChatGoogleGenerativeAI
from google.api_core.exceptions import DeadlineExceeded, InternalServerError, ResourceExhausted, ServiceUnavailable
from app.config import get_settings
from app.core.exceptions import ModelConfigurationError

T = TypeVar("T", bound=BaseModel)


@lru_cache(maxsize=4)
def _model(model_name: str, api_key: str, timeout: int):
    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        timeout=timeout,
        max_retries=0,
    )


def build_structured_model(schema: Type[T]) -> Runnable:
    settings = get_settings()
    key = settings.gemini_api_key.strip()
    if not key or key.lower().startswith("replace_"):
        raise ModelConfigurationError("Gemini is not configured. Add GEMINI_API_KEY to backend/.env.")
    primary = _model(settings.gemini_model, key, settings.request_timeout_seconds).with_structured_output(schema)
    chain = primary.with_retry(
        retry_if_exception_type=(TimeoutError, ConnectionError, DeadlineExceeded, InternalServerError, ResourceExhausted, ServiceUnavailable),
        stop_after_attempt=2,
        wait_exponential_jitter=True,
    )
    fallback_name = settings.fallback_model.strip()
    if fallback_name and fallback_name != settings.gemini_model:
        fallback = _model(fallback_name, key, settings.request_timeout_seconds).with_structured_output(schema)
        chain = chain.with_fallbacks([fallback])
    return chain

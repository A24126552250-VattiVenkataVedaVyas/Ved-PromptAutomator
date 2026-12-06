"""HTTP routes. One parametrised endpoint serves every analysis task."""
import hashlib
import logging
from functools import lru_cache
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.chains.base import BaseAnalysisChain
from app.chains.ecommerce import EcommerceChain
from app.chains.medical import MedicalChain
from app.chains.quantum import QuantumChain
from app.config import get_settings
from app.core.cache import TTLCache
from app.core.exceptions import (
    InputRejectedError,
    ModelConfigurationError,
    ModelExecutionError,
    ModelTimeoutError,
)
from app.core.security import validate_query
from app.schemas.common import AnalysisRequest, TaskName
from app.services.report_service import to_markdown

logger = logging.getLogger("promptguard.routes")
router = APIRouter(prefix="/api/v1", tags=["analysis"])

TASK_CHAINS: dict[str, type[BaseAnalysisChain[Any]]] = {
    "ecommerce": EcommerceChain,
    "medical": MedicalChain,
    "quantum": QuantumChain,
}


class AnalysisResponse(BaseModel):
    task: TaskName
    result: dict[str, Any]
    report_markdown: str
    cached: bool = False


@lru_cache(maxsize=8)
def _chain_instance(chain_cls: type[BaseAnalysisChain[Any]]) -> BaseAnalysisChain[Any]:
    """Build each pipeline once and reuse it; construction failures are not cached."""
    return chain_cls()


@lru_cache(maxsize=1)
def _response_cache() -> TTLCache[AnalysisResponse]:
    settings = get_settings()
    return TTLCache(settings.cache_max_entries, settings.cache_ttl_seconds)


def _cache_key(task: str, query: str) -> str:
    # Hash the query so cache keys never retain user text.
    return f"{task}:{hashlib.sha256(query.encode('utf-8')).hexdigest()}"


@router.post("/analyze/{task}", response_model=AnalysisResponse)
async def analyze(task: TaskName, payload: AnalysisRequest) -> AnalysisResponse:
    try:
        query = validate_query(payload.query, get_settings().max_query_length)
    except InputRejectedError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    cache = _response_cache()
    key = _cache_key(task, query)
    hit = cache.get(key)
    if hit is not None:
        return hit.model_copy(update={"cached": True})

    try:
        result = await _chain_instance(TASK_CHAINS[task]).arun(query)
    except InputRejectedError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ModelConfigurationError as exc:
        logger.error("Model configuration error: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ModelTimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc)) from exc
    except ModelExecutionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    response = AnalysisResponse(task=task, result=result.model_dump(), report_markdown=to_markdown(task, result))
    cache.set(key, response)
    return response

def warm_up() -> None:
    """Build every pipeline once at startup so the first request is not slower."""
    for chain_cls in TASK_CHAINS.values():
        try:
            _chain_instance(chain_cls)
        except Exception as exc:  # never block startup
            logger.warning("Warm-up skipped: %s", type(exc).__name__)
            return
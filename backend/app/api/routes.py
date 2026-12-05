from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.schemas.common import AnalysisRequest
from app.chains.ecommerce import EcommerceChain
from app.chains.medical import MedicalChain
from app.chains.quantum import QuantumChain
from app.core.exceptions import InputRejectedError, ModelConfigurationError, ModelExecutionError
from app.services.report_service import to_markdown

router = APIRouter(prefix="/api/v1", tags=["analysis"])


class AnalysisResponse(BaseModel):
    task: str
    result: dict
    report_markdown: str


def _execute(task: str, request: AnalysisRequest, chain_type):
    try:
        result = chain_type().run(request.query)
        return AnalysisResponse(task=task, result=result.model_dump(), report_markdown=to_markdown(task, result))
    except InputRejectedError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ModelConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ModelExecutionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.post("/analyze/ecommerce", response_model=AnalysisResponse)
def analyze_ecommerce(request: AnalysisRequest):
    return _execute("ecommerce", request, EcommerceChain)


@router.post("/analyze/medical", response_model=AnalysisResponse)
def analyze_medical(request: AnalysisRequest):
    return _execute("medical", request, MedicalChain)


@router.post("/analyze/quantum", response_model=AnalysisResponse)
def analyze_quantum(request: AnalysisRequest):
    return _execute("quantum", request, QuantumChain)

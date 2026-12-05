import pytest
from pydantic import ValidationError
from app.schemas.ecommerce import EcommerceOutput
from app.schemas.medical import MedicalOutput
from app.schemas.quantum import QuantumOutput


def test_ecommerce_rejects_unmatched_mitigation(ecommerce_result):
    payload = ecommerce_result.model_dump()
    payload["mitigations"][0]["risk_title"] = "Unmatched risk"
    with pytest.raises(ValidationError):
        EcommerceOutput.model_validate(payload)


def test_medical_requires_exact_five_pros(medical_result):
    payload = medical_result.model_dump()
    payload["pros"] = payload["pros"][:4]
    with pytest.raises(ValidationError):
        MedicalOutput.model_validate(payload)


def test_quantum_requires_exact_five_points(quantum_result):
    payload = quantum_result.model_dump()
    payload["quantum_comparison_points"] = payload["quantum_comparison_points"][:4]
    with pytest.raises(ValidationError):
        QuantumOutput.model_validate(payload)

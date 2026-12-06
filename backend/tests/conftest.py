import pytest
from langchain_core.runnables import RunnableLambda
from app.api import routes
from app.config import get_settings
from app.core.rate_limit import SlidingWindowRateLimiter
from app.main import app
from app.schemas.ecommerce import EcommerceOutput, EcommerceExample
from app.schemas.medical import MedicalOutput
from app.schemas.quantum import QuantumOutput
from app.schemas.common import DetailedBullet, RiskItem, MitigationItem


@pytest.fixture(autouse=True)
def isolated_app_state():
    """Give every test a fresh response cache and rate limiter."""
    routes._response_cache().clear()
    app.state.rate_limiter = SlidingWindowRateLimiter(get_settings().rate_limit_per_minute)
    yield


def risk_bundle():
    risks = [RiskItem(title=f"Risk {i}", description="A sufficiently detailed description of the operational risk and its consequences.", likelihood="Medium", impact="High", affected_operation="Core workflow") for i in range(1, 4)]
    mitigations = [MitigationItem(risk_title=f"Risk {i}", reduction_prevention="A documented policy prevents unsafe execution and defines operational limits.", technical_safeguards="Validation, monitoring, thresholds and alerting constrain unexpected behavior.", human_intervention="Escalate for human review whenever confidence is low or impact exceeds policy limits.") for i in range(1, 4)]
    return risks, mitigations


@pytest.fixture
def ecommerce_result():
    risks, mitigations = risk_bundle()
    return EcommerceOutput(feasibility_analysis="A detailed feasibility assessment of medium-criticality commerce workflows, with approval thresholds, auditability and operational controls explained clearly.", examples=[EcommerceExample(title=f"Workflow {i}", description="A detailed practical workflow description with data inputs, model role, boundaries and human approval requirements.", automation_level="Semi-automated with approval for high-impact actions") for i in range(1, 6)], risks=risks, mitigations=mitigations, final_conclusion="A detailed conclusion that recommends bounded automation, monitoring and human approval for material business decisions.")


@pytest.fixture
def medical_result():
    risks, mitigations = risk_bundle()
    bullet = lambda label: [DetailedBullet(heading=f"{label} {i}", explanation="A detailed explanation of the benefit or limitation, including the mechanism, operational context and practical consequence.") for i in range(1, 6)]
    return MedicalOutput(is_possible_and_safe="A detailed safety assessment distinguishing administrative support and clinician decision support from autonomous diagnosis and treatment, with clinical oversight explained.", pros=bullet("Benefit"), cons=bullet("Limitation"), risks=risks, mitigations=mitigations, final_conclusion="A detailed conclusion emphasizing clinician accountability, validation, privacy controls and continuous safety monitoring.")


@pytest.fixture
def quantum_result():
    bullet = lambda label: [DetailedBullet(heading=f"{label} {i}", explanation="A detailed comparison of current capabilities, practical constraints and likely application boundaries in real deployments.") for i in range(1, 6)]
    return QuantumOutput(introduction="A detailed introduction distinguishing classical AI from quantum computing, including their computational models and current engineering maturity.", low_criticality_feasibility="A sufficiently detailed explanation of low-criticality feasibility, practical examples and why classical solutions dominate today.", medium_criticality_feasibility="A sufficiently detailed explanation of medium-criticality feasibility, hybrid optimization possibilities and present limitations.", high_criticality_feasibility="A sufficiently detailed explanation of high-criticality feasibility, validation needs, current hardware constraints and safety concerns.", ai_comparison_points=bullet("AI"), quantum_comparison_points=bullet("Quantum"), final_conclusion="A detailed conclusion explaining complementary roles and why quantum systems are not general-purpose replacements for AI.")


@pytest.fixture
def mock_ecommerce(ecommerce_result):
    return RunnableLambda(lambda _: ecommerce_result)


@pytest.fixture
def mock_medical(medical_result):
    return RunnableLambda(lambda _: medical_result)


@pytest.fixture
def mock_quantum(quantum_result):
    return RunnableLambda(lambda _: quantum_result)

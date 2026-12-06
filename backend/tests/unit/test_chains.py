from app.chains.ecommerce import EcommerceChain
from app.chains.medical import MedicalChain
from app.chains.quantum import QuantumChain


def test_ecommerce_chain_returns_exact_contract(mock_ecommerce):
    result = EcommerceChain(llm=mock_ecommerce).run("Explain safe AI automation in retail.")
    assert len(result.examples) == 5 and len(result.risks) == len(result.mitigations) == 3


def test_medical_chain_returns_five_pros_and_cons(mock_medical):
    result = MedicalChain(llm=mock_medical).run("Explain safe automation in clinical settings.")
    assert len(result.pros) == len(result.cons) == 5


def test_quantum_chain_returns_five_comparison_points_each(mock_quantum):
    result = QuantumChain(llm=mock_quantum).run("Compare AI and quantum computing for automation.")
    assert len(result.ai_comparison_points) == len(result.quantum_comparison_points) == 5


def test_chain_wraps_provider_failure_as_safe_domain_error():
    import pytest
    from langchain_core.runnables import RunnableLambda
    from app.core.exceptions import ModelExecutionError

    def fail(_):
        raise RuntimeError("provider internal detail")

    chain = EcommerceChain(llm=RunnableLambda(fail))
    with pytest.raises(ModelExecutionError, match="analysis could not be completed"):
        chain.run("Explain safe AI automation in retail.")


def test_chain_retries_once_on_malformed_output(ecommerce_result):
    from langchain_core.runnables import RunnableLambda

    calls = {"count": 0}

    def flaky(_):
        calls["count"] += 1
        return {} if calls["count"] == 1 else ecommerce_result

    result = EcommerceChain(llm=RunnableLambda(flaky)).run("Explain safe AI automation in retail.")
    assert calls["count"] == 2
    assert len(result.examples) == 5


def test_chain_gives_up_after_repeated_malformed_output():
    import pytest
    from langchain_core.runnables import RunnableLambda
    from app.core.exceptions import ModelExecutionError

    with pytest.raises(ModelExecutionError):
        EcommerceChain(llm=RunnableLambda(lambda _: {})).run("Explain safe AI automation in retail.")


def test_async_run_returns_contract(mock_medical):
    import asyncio

    result = asyncio.run(MedicalChain(llm=mock_medical).arun("Explain safe automation in clinical settings."))
    assert len(result.pros) == len(result.cons) == 5


def test_async_run_wraps_provider_failure():
    import asyncio
    import pytest
    from langchain_core.runnables import RunnableLambda
    from app.core.exceptions import ModelExecutionError

    def fail(_):
        raise RuntimeError("provider internal detail")

    chain = QuantumChain(llm=RunnableLambda(fail))
    with pytest.raises(ModelExecutionError, match="analysis could not be completed"):
        asyncio.run(chain.arun("Compare AI and quantum computing for automation."))


def test_async_run_rejects_invalid_input(mock_quantum):
    import asyncio
    import pytest
    from app.core.exceptions import InputRejectedError

    with pytest.raises(InputRejectedError):
        asyncio.run(QuantumChain(llm=mock_quantum).arun("short"))

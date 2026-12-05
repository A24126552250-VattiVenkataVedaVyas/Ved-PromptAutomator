from fastapi.testclient import TestClient
from app.main import app
from app.api import routes


def test_health_endpoint():
    response = TestClient(app).get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.headers.get("x-request-id")


def test_invalid_body_is_rejected():
    response = TestClient(app).post("/api/v1/analyze/ecommerce", json={"query": "tiny"})
    assert response.status_code == 422


def test_ecommerce_endpoint_returns_structured_report(monkeypatch, ecommerce_result):
    class FakeChain:
        def run(self, _query):
            return ecommerce_result

    monkeypatch.setattr(routes, "EcommerceChain", FakeChain)
    response = TestClient(app).post("/api/v1/analyze/ecommerce", json={"query": "Explain safe AI automation in retail."})
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["result"]["examples"]) == 5
    assert "Ecommerce Analysis" in payload["report_markdown"]

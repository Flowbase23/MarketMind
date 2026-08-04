from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_health_reports_paper_only():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "mode": "PAPER_ONLY"}


def test_order_endpoint_records_a_paper_order():
    response = client.post(
        "/api/orders",
        json={"symbol": "AAPL", "side": "BUY", "quantity": 1},
    )

    assert response.status_code == 200
    order = response.json()
    assert order["symbol"] == "AAPL"
    assert order["side"] == "BUY"
    assert order["status"] == "FILLED"

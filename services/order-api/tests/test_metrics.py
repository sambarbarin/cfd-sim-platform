from fastapi.testclient import TestClient
from prometheus_client import REGISTRY


def test_metrics_count_orders_and_requests(client: TestClient) -> None:
    labels = {"symbol": "EURUSD", "side": "BUY"}
    before = REGISTRY.get_sample_value("order_api_orders_total", labels) or 0.0

    resp = client.post("/orders", json={"symbol": "EURUSD", "side": "BUY", "quantity": "1"})
    assert resp.status_code == 201
    assert REGISTRY.get_sample_value("order_api_orders_total", labels) == before + 1

    body = client.get("/metrics").text
    assert 'order_api_http_requests_total{method="POST",route="/orders",status="201"}' in body
    assert "order_api_http_request_duration_seconds_bucket" in body

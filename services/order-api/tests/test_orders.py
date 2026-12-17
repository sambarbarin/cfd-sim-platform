from decimal import Decimal as D

import pytest
from fastapi.testclient import TestClient

from app.domain import Quote
from app.prices import parse_tick


def test_readyz_checks_database(client: TestClient) -> None:
    assert client.get("/readyz").json() == {"status": "ready"}


def test_create_order_fills_at_ask(client: TestClient) -> None:
    resp = client.post("/orders", json={"symbol": "EURUSD", "side": "BUY", "quantity": "100"})
    assert resp.status_code == 201
    body = resp.json()
    assert D(body["fill_price"]) == D("1.0805")
    assert D(body["quantity"]) == D(100)


def test_order_without_price_returns_503(client: TestClient) -> None:
    resp = client.post("/orders", json={"symbol": "NOPE", "side": "BUY", "quantity": "1"})
    assert resp.status_code == 503


@pytest.mark.parametrize("quantity", ["0", "-1"])
def test_invalid_quantity_is_rejected(client: TestClient, quantity: str) -> None:
    resp = client.post("/orders", json={"symbol": "EURUSD", "side": "BUY", "quantity": quantity})
    assert resp.status_code == 422


def test_positions_after_round_trip(client: TestClient) -> None:
    client.post("/orders", json={"symbol": "EURUSD", "side": "BUY", "quantity": "10"})
    client.post("/orders", json={"symbol": "EURUSD", "side": "SELL", "quantity": "10"})
    resp = client.get("/positions")
    assert resp.status_code == 200
    body = resp.json()
    (pos,) = body["positions"]
    assert D(pos["net_quantity"]) == 0
    assert D(pos["realized_pnl"]) == D(10) * (D("1.0795") - D("1.0805"))
    assert D(body["total_margin"]) == 0


def test_positions_open_long_has_margin(client: TestClient) -> None:
    client.post("/orders", json={"symbol": "EURUSD", "side": "BUY", "quantity": "100"})
    body = client.get("/positions").json()
    assert D(body["total_margin"]) == D(100) * D("1.0795") * D("0.05")
    assert D(body["total_unrealized_pnl"]) == D(100) * (D("1.0795") - D("1.0805"))


def test_parse_tick_converts_scaled_prices() -> None:
    quote = parse_tick('{"symbol":"EURUSD","bid":107995,"ask":108005,"time":"x"}')
    assert quote == Quote("EURUSD", bid=D("1.07995"), ask=D("1.08005"))

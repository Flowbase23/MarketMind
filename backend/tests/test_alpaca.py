import json
from io import BytesIO
from urllib.error import URLError

import pytest

from backend.broker import AlpacaBroker, AlpacaBrokerError


class Response:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode()

    def read(self):
        return self.payload


def opener_for(payload, seen):
    def opener(request, timeout):
        seen.append(request)
        return Response(payload)
    return opener


def test_alpaca_requires_credentials(monkeypatch):
    monkeypatch.delenv("ALPACA_API_KEY", raising=False)
    monkeypatch.delenv("ALPACA_API_SECRET", raising=False)
    with pytest.raises(AlpacaBrokerError, match="ALPACA_API_KEY"):
        AlpacaBroker()


def test_alpaca_rejects_live_endpoint():
    with pytest.raises(ValueError, match="paper endpoint"):
        AlpacaBroker("key", "secret", endpoint="https://api.alpaca.markets")


def test_response_mapping_and_positions():
    seen = []
    broker = AlpacaBroker("key", "secret", opener=opener_for([
        {"symbol": "AAPL", "qty": "3", "avg_entry_price": "190.25"}
    ], seen))
    positions = broker.positions()
    assert positions[0].symbol == "AAPL"
    assert positions[0].quantity == 3
    assert positions[0].average_price == 190.25
    assert seen[0].full_url == "https://paper-api.alpaca.markets/v2/positions"


def test_order_submission_maps_order_and_uses_paper_url():
    seen = []
    broker = AlpacaBroker("key", "secret", opener=opener_for({
        "id": "alpaca-1", "symbol": "MSFT", "qty": "2", "side": "buy",
        "status": "accepted", "submitted_at": "2025-01-01T12:00:00Z",
    }, seen))
    order = broker.submit("MSFT", "BUY", 2, 100, "strategy")
    assert order.id == "alpaca-1"
    assert order.symbol == "MSFT"
    assert order.quantity == 2
    assert order.status == "ACCEPTED"
    assert seen[0].full_url == "https://paper-api.alpaca.markets/v2/orders"
    assert json.loads(seen[0].data)["time_in_force"] == "day"


def test_network_errors_are_clear():
    def failing(*args, **kwargs):
        raise URLError("offline")
    broker = AlpacaBroker("key", "secret", opener=failing)
    with pytest.raises(AlpacaBrokerError, match="network error"):
        broker.account()

"""Broker implementations.

PaperBroker is deterministic and remains the application default. AlpacaBroker is
an explicit, paper-only integration for opt-in use by callers.
"""
from datetime import datetime, timezone
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4

from .models import Order, Position


class AlpacaBrokerError(RuntimeError):
    """A clear, safe-to-display Alpaca integration failure."""


class PaperBroker:
    def __init__(self, risk):
        self.risk = risk
        self.orders = []
        self.positions = {}
        self.cash = 100000.0

    def submit(self, symbol, side, quantity, price, reason):
        ok, msg = self.risk.validate(symbol, side, quantity, price)
        status = 'FILLED' if ok else 'REJECTED'
        if ok:
            cost = quantity * price * (1 if side == 'BUY' else -1)
            self.cash -= cost
            p = self.positions.get(symbol, Position(symbol, 0, price))
            p.quantity += quantity if side == 'BUY' else -quantity
            p.average_price = price
            self.positions[symbol] = p
        order = Order(str(uuid4())[:8], symbol, side, quantity, price, status,
                      f'{reason} Risk: {msg}', datetime.now(timezone.utc))
        self.orders.insert(0, order)
        return order


class AlpacaBroker:
    """Alpaca REST adapter restricted to the Alpaca paper-trading API.

    Credentials are read at construction (or can be passed explicitly for tests)
    and are never included in exceptions. ``opener`` is injectable to keep tests
    entirely offline; production callers use the standard-library urlopen.
    """

    PAPER_ENDPOINT = "https://paper-api.alpaca.markets"

    def __init__(self, api_key=None, api_secret=None, *, opener=urlopen,
                 endpoint=PAPER_ENDPOINT, timeout=15):
        if endpoint != self.PAPER_ENDPOINT or "paper-api" not in endpoint:
            raise ValueError("AlpacaBroker only supports the Alpaca paper endpoint")
        self.api_key = api_key or os.getenv("ALPACA_API_KEY")
        self.api_secret = api_secret or os.getenv("ALPACA_API_SECRET")
        if not self.api_key or not self.api_secret:
            raise AlpacaBrokerError(
                "Alpaca paper trading requires ALPACA_API_KEY and ALPACA_API_SECRET"
            )
        self.endpoint = self.PAPER_ENDPOINT
        self._opener = opener
        self.timeout = timeout

    def _request(self, method, path, payload=None):
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(self.endpoint + path, data=body, method=method,
                          headers={"APCA-API-KEY-ID": self.api_key,
                                   "APCA-API-SECRET-KEY": self.api_secret,
                                   "Accept": "application/json",
                                   "Content-Type": "application/json"})
        try:
            response = self._opener(request, timeout=self.timeout)
            raw = response.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise AlpacaBrokerError(f"Alpaca API error ({exc.code}): {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise AlpacaBrokerError(f"Alpaca network error: {exc}") from exc
        except (ValueError, json.JSONDecodeError) as exc:
            raise AlpacaBrokerError("Alpaca returned invalid JSON") from exc

    @staticmethod
    def _timestamp(value):
        if not value:
            return datetime.now(timezone.utc)
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    def _order(self, data, reason="Alpaca paper order"):
        side = str(data.get("side", "BUY")).upper()
        qty = float(data.get("qty", data.get("quantity", 0)) or 0)
        price = float(data.get("filled_avg_price") or data.get("limit_price") or 0)
        return Order(str(data.get("id", "")), str(data.get("symbol", "")), side,
                     int(qty), price, str(data.get("status", "UNKNOWN")).upper(),
                     reason, self._timestamp(data.get("submitted_at") or data.get("created_at")))

    def account(self):
        """Return the Alpaca account payload (paper account only)."""
        return self._request("GET", "/v2/account")

    def positions(self):
        """Return broker positions mapped to the domain Position model."""
        return [Position(str(item["symbol"]), int(float(item.get("qty", 0))),
                         float(item.get("avg_entry_price", 0)))
                for item in self._request("GET", "/v2/positions")]

    def submit(self, symbol, side, quantity, price=0, reason=""):
        data = self._request("POST", "/v2/orders", {
            "symbol": symbol, "qty": str(quantity), "side": side.lower(),
            "type": "market", "time_in_force": "day",
        })
        return self._order(data, reason or "Alpaca paper order")

    def status(self, order_id):
        return self._order(self._request("GET", f"/v2/orders/{order_id}"))

    def cancel(self, order_id):
        self._request("DELETE", f"/v2/orders/{order_id}")
        return True

    def sync(self):
        """Fetch current account and positions, returning mapped positions."""
        self.account()
        return self.positions()

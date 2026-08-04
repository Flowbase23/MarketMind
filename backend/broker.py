"""Broker adapters. Live execution is opt-in and fails closed."""
import json, os
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4
from .models import Order, Position

class AlpacaBrokerError(RuntimeError):
    """Safe, non-secret broker integration failure."""

class PaperBroker:
    mode = "PAPER"
    def __init__(self, risk):
        self.risk, self.orders, self.positions, self.cash = risk, [], {}, 100000.0
    def submit(self, symbol, side, quantity, price, reason):
        ok, msg = self.risk.validate(symbol, side, quantity, price)
        status = 'FILLED' if ok else 'REJECTED'
        if ok:
            self.cash -= quantity * price * (1 if side == 'BUY' else -1)
            p = self.positions.get(symbol, Position(symbol, 0, price))
            p.quantity += quantity if side == 'BUY' else -quantity; p.average_price = price
            self.positions[symbol] = p
        order = Order(str(uuid4())[:8], symbol, side, quantity, price, status,
                      f'{reason} Risk: {msg}', datetime.now(timezone.utc))
        self.orders.insert(0, order); return order

class AlpacaBroker:
    PAPER_ENDPOINT = "https://paper-api.alpaca.markets"
    LIVE_ENDPOINT = "https://api.alpaca.markets"
    LIVE_CONFIRMATION = "I_UNDERSTAND_LIVE_TRADING"
    mode = "PAPER"
    def __init__(self, api_key=None, api_secret=None, *, risk=None, mode=None,
                 confirmation=None, opener=urlopen, timeout=15, audit_log=None):
        self.mode = str(mode or os.getenv("ALPACA_TRADING_MODE", "paper")).lower()
        if self.mode not in ("paper", "live"):
            raise AlpacaBrokerError("ALPACA_TRADING_MODE must be 'paper' or 'live'")
        confirmation = confirmation if confirmation is not None else os.getenv("ALPACA_LIVE_CONFIRMATION")
        if self.mode == "live" and confirmation != self.LIVE_CONFIRMATION:
            raise AlpacaBrokerError("Live trading requires exact ALPACA_LIVE_CONFIRMATION")
        self.api_key = api_key or os.getenv("ALPACA_API_KEY")
        self.api_secret = api_secret or os.getenv("ALPACA_API_SECRET")
        if not self.api_key or not self.api_secret:
            raise AlpacaBrokerError("Alpaca credentials are required at broker construction")
        self.risk = risk
        self.endpoint = self.LIVE_ENDPOINT if self.mode == "live" else self.PAPER_ENDPOINT
        self._opener, self.timeout = opener, timeout
        self.audit_log = audit_log if audit_log is not None else []
        self._shutdown = False
        self._live_confirmation = self.mode == "live"
    @property
    def is_live(self): return self.mode == "live"
    def emergency_shutdown(self):
        """Engage a process-local fail-closed kill switch; it cannot be undone."""
        self._shutdown = True
    def _audit(self, *, intent, validation, response=None, error=None):
        # Deliberately store no headers, credentials, request URLs, or raw responses.
        # Redact credential values even if a caller accidentally places one in a reason.
        def scrub(value):
            if isinstance(value, dict): return {k: scrub(v) for k, v in value.items()}
            if isinstance(value, list): return [scrub(v) for v in value]
            if isinstance(value, str):
                return value.replace(self.api_key, "[REDACTED]").replace(self.api_secret, "[REDACTED]")
            return value
        self.audit_log.append({"timestamp": datetime.now(timezone.utc).isoformat(),
            "mode": self.mode.upper(), "order_intent": scrub(intent),
            "validation": scrub(validation), "broker_response": scrub(response or {}),
            "error": scrub(error)})
    def _request(self, method, path, payload=None):
        body = None if payload is None else json.dumps(payload).encode()
        req = Request(self.endpoint + path, data=body, method=method, headers={
            "APCA-API-KEY-ID": self.api_key, "APCA-API-SECRET-KEY": self.api_secret,
            "Accept": "application/json", "Content-Type": "application/json"})
        try:
            response = self._opener(req, timeout=self.timeout); raw = response.read()
            return json.loads(raw.decode()) if raw else {}
        except HTTPError as exc:
            raise AlpacaBrokerError(f"Alpaca API error ({exc.code})") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise AlpacaBrokerError("Alpaca network error") from exc
        except (ValueError, json.JSONDecodeError) as exc:
            raise AlpacaBrokerError("Alpaca returned invalid JSON") from exc
    @staticmethod
    def _timestamp(value):
        return datetime.fromisoformat(value.replace("Z", "+00:00")) if value else datetime.now(timezone.utc)
    def _order(self, data, reason="Alpaca order"):
        qty = float(data.get("qty", data.get("quantity", 0)) or 0)
        return Order(str(data.get("id", "")), str(data.get("symbol", "")),
            str(data.get("side", "BUY")).upper(), int(qty),
            float(data.get("filled_avg_price") or data.get("limit_price") or 0),
            str(data.get("status", "UNKNOWN")).upper(), reason,
            self._timestamp(data.get("submitted_at") or data.get("created_at")))
    def submit(self, symbol, side, quantity, price=0, reason=""):
        intent = {"symbol": symbol, "side": side, "quantity": quantity, "price": price, "reason": reason}
        if self._shutdown:
            self._audit(intent=intent, validation={"ok": False, "message": "Emergency shutdown active"})
            raise AlpacaBrokerError("Emergency shutdown active; order blocked")
        if self.risk is None:
            self._audit(intent=intent, validation={"ok": False, "message": "Risk gate required"})
            raise AlpacaBrokerError("Risk gate is required before every Alpaca order")
        ok, msg = self.risk.validate(symbol, side, quantity, price)
        validation = {"ok": ok, "message": msg}
        if not ok:
            self._audit(intent=intent, validation=validation)
            return Order(str(uuid4())[:8], symbol, side, quantity, price, "REJECTED", f"{reason} Risk: {msg}", datetime.now(timezone.utc))
        try:
            data = self._request("POST", "/v2/orders", {"symbol": symbol, "qty": str(quantity), "side": side.lower(), "type": "market", "time_in_force": "day"})
            order = self._order(data, reason or f"Alpaca {self.mode} order")
            self._audit(intent=intent, validation=validation, response={"id": order.id, "status": order.status, "symbol": order.symbol})
            return order
        except AlpacaBrokerError as exc:
            self._audit(intent=intent, validation=validation, error=str(exc)); raise
    def account(self): return self._request("GET", "/v2/account")
    def positions(self):
        return [Position(str(x["symbol"]), int(float(x.get("qty", 0))), float(x.get("avg_entry_price", 0))) for x in self._request("GET", "/v2/positions")]
    def status(self, order_id): return self._order(self._request("GET", f"/v2/orders/{order_id}"))
    def cancel(self, order_id): self._request("DELETE", f"/v2/orders/{order_id}"); return True
    def sync(self): self.account(); return self.positions()

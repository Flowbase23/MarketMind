# MarketMind QuantPilot MVP

A dark, seeded market dashboard with explainable trend signals and a mandatory deterministic paper-trading risk gate. **Paper mode is the only mode; no credentials or broker APIs are used.**

## Run
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 3000
# visit http://localhost:3000
pytest -q
# or docker compose up --build
```

## Architecture
`MarketData`, `Strategy`, `RiskGate`, and `Broker` protocols in `backend/models.py` keep integrations replaceable. `SeededMarketData` generates repeatable in-memory candles. Indicators (RSI, EMA, SMA, MACD, ATR) feed `TrendFollowingStrategy`; every order passes `HardRiskGate` before `PaperBroker` records it. Defaults: $10,000 max position value, $500 maximum daily loss, and $1,000 circuit breaker. Orders retain the strategy explanation and risk result.

## Explicit limitations
This MVP has no live trading, real broker/market-data integrations, authentication, persistence, advanced ML, or production deployment. The seeded prices are for UI/testing only. Do not use it for financial decisions.

## Alpaca guarded mode (explicit opt-in; not production-ready)

The deterministic `PaperBroker` remains the default and the API reports `PAPER`. The optional `AlpacaBroker` reads credentials only at construction and uses the paper endpoint unless `ALPACA_TRADING_MODE=live` **and** `ALPACA_LIVE_CONFIRMATION=I_UNDERSTAND_LIVE_TRADING` are both exact. Live mode is never inferred from credentials or an endpoint. A risk gate is mandatory before every order; the process-local emergency shutdown blocks subsequent orders. Audit entries contain mode, intent, validation, and a minimal broker response, never credentials, headers, URLs, or raw payloads. All tests use mocked HTTP only. No credentials should be placed in this repository; this capability is not production-ready and no live deployment is enabled.

# MarketMind QuantPilot MVP

A dark, seeded market dashboard with explainable trend signals and a mandatory deterministic paper-trading risk gate. **Paper mode is the only mode; no credentials or broker APIs are used.**

## Run
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 3000
# visit http://localhost:3000
pytest -q
# API health smoke check (in another terminal while uvicorn is running)
curl -fsS http://localhost:3000/api/health
# expected: {"status":"ok","mode":"PAPER_ONLY"}
# or docker compose up --build
```

## Architecture
`MarketData`, `Strategy`, `RiskGate`, and `Broker` protocols in `backend/models.py` keep integrations replaceable. `SeededMarketData` generates repeatable in-memory candles. Indicators (RSI, EMA, SMA, MACD, ATR) feed `TrendFollowingStrategy`; every order passes `HardRiskGate` before `PaperBroker` records it. Defaults: $10,000 max position value, $500 maximum daily loss, and $1,000 circuit breaker. Orders retain the strategy explanation and risk result.

## Explicit limitations
This MVP has no live trading, real broker/market-data integrations, authentication, persistence, advanced ML, or production deployment. The seeded prices are for UI/testing only. Do not use it for financial decisions.

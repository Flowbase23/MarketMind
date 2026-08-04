# MarketMind QuantPilot MVP

A dark, seeded market dashboard with explainable trend signals and a mandatory deterministic paper-trading risk gate. **Paper mode is the only mode; live trading is disabled.** The deterministic `PaperBroker` remains the default; `AlpacaBroker` is an opt-in paper endpoint adapter.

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

## Optional Alpaca paper adapter
Set these environment variables only when explicitly constructing `AlpacaBroker`:

```bash
export ALPACA_API_KEY=your_paper_key
export ALPACA_API_SECRET=your_paper_secret
```

`AlpacaBroker` is hard-coded to `https://paper-api.alpaca.markets`; it rejects any other endpoint, including Alpaca's live endpoint. Missing credentials fail at adapter construction, and network/API failures raise `AlpacaBrokerError`. No live execution, live credentials, or live configuration is supported in this project. The API still defaults to deterministic `PaperBroker` when no Alpaca adapter is selected.

## Explicit limitations
This MVP has no live trading, authentication, persistence, advanced ML, or production deployment. Alpaca integration is paper-only and opt-in. The seeded prices are for UI/testing only. Do not use it for financial decisions.

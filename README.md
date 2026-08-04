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

## Safety/readiness controls (not live enablement)
- **Authentication/RBAC:** API reads require a bearer token mapped by `MARKETMIND_AUTH_TOKENS` (JSON such as `{"read-token":"read-only","operator-token":"operator","admin-token":"admin"}`). Orders require operator/admin; emergency shutdown and audit require admin. Missing auth configuration fails closed. Production must use an OIDC/mTLS gateway, a secret manager, rotation, short-lived tokens, and never commit token values.
- **Audit:** SQLite events at `AUDIT_DB_PATH` (replaceable `AuditRepository`) capture redacted intent, validation, PAPER mode, actor, broker result/error, and timestamps. Never store credentials or raw provider payloads.
- **Deployment:** Docker and compose force PAPER mode and run as non-root with a persistent `/data` volume. `/api/health` is liveness; `/api/readiness` reports configuration blockers. Production requires a secret-managed auth provider and independent review; credentials do not enable live trading.
- **Monitoring:** structured `marketmind` order events and counters for orders, risk rejections, broker errors, and shutdown state are exposed through authenticated `/api/metrics` and health.
- **Reconciliation:** `backend/reconciliation.py` provides a replaceable broker protocol and mismatch-only comparison for positions/orders. It never submits corrective orders; use mocked broker snapshots in tests.

### Paper-to-live readiness gate (evidence template)
Live remains disabled. An owner decision is required before any change: **OWNER APPROVAL: NOT GRANTED**.

- [ ] Independent security review of authentication, authorization, secrets, network, and audit retention (evidence/link: ___; reviewer/date: ___)
- [ ] Persistent backup/restore and tamper/retention test for audit events (evidence: ___)
- [ ] Paper soak, reconciliation mismatch drills, kill-switch drill, and incident runbook (evidence: ___)
- [ ] Broker/account limits, credentials and least privilege reviewed by owner (evidence: ___)
- [ ] Deployment approval, monitoring alerts, rollback, and two-person change control (evidence: ___)
- [ ] Owner explicitly approves enabling live configuration in a separate change (name/date/signature: ___)

This checklist is evidence collection only and does not authorize trading or claim production readiness.

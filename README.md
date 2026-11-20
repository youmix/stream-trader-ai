# Stream Trader AI — BTC-only weekend data capture + Flink Phase 0 scaffold

Independent event-driven trading research project. **Current active focus: BTCUSDT spot public data collection from Binance and Bybit.** Legacy XAUUSD Flink templates are experimental and not connected; BTC-specific Flink SQL is not yet implemented.

**Status: scaffold / local tests only. NOT connected to Kafka, Confluent Cloud, MT5 or MetaAPI. NO actual orders.**

## BTC collector (current focus)

Public trade collection for the weekend is implemented, but **not started by this repository**. A machine must run it continuously:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-btc.txt
python -m services.btc_collector --output data/btc --duration-hours 72
```

See [BTC collector guide](docs/btc-weekend-collector.md). No authentication or orders. Data is written locally into `data/btc/` (gitignored). Live venue connectivity has NOT yet been verified. This collector does not send data to Kafka yet.

## What's included (legacy Phase 0 prototype)
- `flink/01_tables.sql`: streaming source/sink declarations (requires provisioned matching Kafka topics/schema)
- `flink/02_candidates.sql`: 30-second aggregation and simple range-expansion candidate detector
- `flink/03_agent_TEMPLATE.sql`: reference template for Confluent Streaming Agent (contains model placeholder; requires tenant verification)
- `services/decision_gateway.py`: fail-closed, pure candidate gate with no broker connectivity
- `tests/`: local unit tests
- `.github/workflows/tests.yml`: cost-free-code unit tests on GitHub Actions, subject to GitHub quota

## Run tests

```bash
python3 -m unittest discover -s tests -v
```

## Cloud execution (manual, not executed)
1. Obtain a Confluent Cloud account and confirm Kafka + Flink + Streaming Agents availability and billing.
2. Provision topic/schema matching the SQL declarations, then run the scripts in order in Confluent Cloud's Flink SQL workspace.
3. Replace the model placeholder only after registering an allowed model. Validate the exact agent WITH options against your tenant/version.
4. Do NOT connect broker execution until a separate demo gateway with idempotency, risk checks and reconciliation is implemented.

## Sources
- https://zenn.dev/data_and_ai/articles/flink_sql_ai_agent_pipeline
- https://docs.confluent.io/cloud/current/flink/reference/statements/create-agent.html
- https://docs.confluent.io/cloud/current/flink/reference/functions/model-inference-functions.html

## Deliberate limitations
The SQL DDL and query are a realistic starting point, **not a claim of successful Flink execution**. Range-expansion threshold `1.0` and max spread `0.50` are example values only. No historical returns or performance claims.

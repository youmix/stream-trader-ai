# Stream Trader AI — Phase 0 starter

Independent research prototype for an event-driven XAUUSD demo trading system using **Confluent Cloud Apache Flink SQL** and, later, **Confluent Streaming Agents**.

**Status: scaffold / local tests only. NOT connected to Kafka, Confluent Cloud, MT5 or MetaAPI. NO actual orders.**

## What's included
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

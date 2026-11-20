# Architecture v0.1

Market data producer → Kafka `market_ticks` → Confluent Cloud Flink SQL (`market_candidates`) → optional AI agent → audit decisions → offline decision validation.

**No broker integration in this initial scaffold.** No live account access, no order side effects, no running cloud resources. The SQL scripts are deployment templates and have not been verified on the user's Confluent tenant. The event thresholds are illustrative and not calibrated trading signals.

## Broker safety contract for future phases
- Reconcile broker orders and positions before any execution.
- Persist order intent and unique decision ID before sending.
- Handle UNKNOWN/timeout by reconciliation, not blind retry.
- Confirm native broker SL and enforce independent kill switch.
- Calculate contract-specific position sizing from account equity, instrument tick value and SL distance.
- Use only DEMO credentials until separately approved and audited.
- Never execute an order directly from `AI_RUN_AGENT` output.

## Future work
- Confluent Cloud topic/schema registration and tenant-specific SQL validation.
- Python/Node market collector, authentication and Kafka integration.
- Model registration, structured decision parsing, archival and actual model cost measurement.
- MetaAPI demo execution gateway with idempotency and fill reconciliation.
- Dashboard and replay / forward-test harness.

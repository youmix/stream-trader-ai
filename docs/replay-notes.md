# Replay protocol (v0.2)

Run from repository root:

```bash
python3 -m unittest discover -s tests -v
python3 -m research.replay research/sample_ticks.csv --latency 3 --cost-per-call 0.01
python3 -m research.replay research/sample_ticks.csv --latency 12 --cost-per-call 0.01
```

The included CSV is **synthetic** and only illustrates the pipeline.
Metrics: total 30s windows, windows satisfying a toy range/spread filter,
post-cooldown candidate count, estimated LLM calls and estimated costs,
theoretical staleness under an **assumed** fixed inference latency.

The counter deliberately does **not** assert that a candidate is profitable,
that an LLM will answer, that broker state is valid, or that a trade is possible.
It cannot determine realized fills, Slippage, PnL, CVD or OI from synthetic Bid/Ask ticks.

**Known fidelity gap:** Confluent's event-time watermark/window finalization,
out-of-order events, Kafka delivery semantics, and Confluent credit/LLM billing
are NOT emulated. The replay uses ideal tumbling 30-second windows with data
sorted by event timestamps. Values for thresholds, estimated per-call costs
and latency are illustrative, not calibrated.

Next: replay actual licensed tick data, measure event throughput, then validate
the exact Flink SQL behavior and end-to-end model latency in Confluent Cloud.
Risk flags in the gateway must eventually be sourced and attested from broker
and independent risk state, not supplied by the LLM.

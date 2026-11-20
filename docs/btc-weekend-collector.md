# BTC-only weekend data collection

**No AI inference, no orders, no credentials, no Confluent consumption.**
The collector receives **spot BTCUSDT executed trades**, not futures data
and not bid/ask quotes. Binance and Bybit are stored separately.

## Start (on a Mac or always-on host)

```bash
git clone https://github.com/youmix/stream-trader-ai.git
cd stream-trader-ai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-btc.txt
python -m unittest discover -s tests -v
python -m services.btc_collector --output data/btc --duration-hours 72
```

The process must stay running. Closing the terminal or sleeping the Mac stops
collection. For unattended running, configure a process supervisor and prevent
system sleep; do NOT rely on GitHub Actions for a permanent WebSocket session.

## Collected fields

`venue`, `symbol`, `trade_id`, `timestamp_ms` (exchange), `received_ms`,
`price`, `qty`, `taker_side`. UTC daily JSONL files in `data/btc`.

## Integrity / limitations

- Each venue has a distinct trade ID space. Never merge/deduplicate solely by price/time.
- Reconnect may leave gaps; logs warn about disconnects. **Backfilling and
  end-to-end gap detection are not implemented.**
- Restart with the same output appends; duplicate trades across reconnects
  are possible. Deduplicate by `(venue, trade_id)` during analysis.
- Public executed trades alone cannot provide the actual spread or order book.
  Add best bid/ask streams separately to apply the old spread filter.
- High-volume raw trades can consume disk space; monitor `du -sh data/btc`.
- This collection does not automatically feed Kafka/Flink; that is a later phase.
- Network access can be restricted by region/provider; test connectivity
  before treating this as production-ready.
- The project currently targets BTC spot only. No live broker orders.

## Source APIs

- Binance Spot: https://github.com/binance/binance-spot-api-docs/blob/master/web-socket-streams.md
- Bybit V5: https://bybit-exchange.github.io/docs/v5/ws/connect
- Bybit trade: https://bybit-exchange.github.io/docs/v5/websocket/public/trade

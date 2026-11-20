"""Offline synthetic/CSV market event replay. No external calls, AI, or orders.

CSV requires event_time (ISO8601 UTC or with offset), bid, ask, symbol.
30-second event-time tumbling windows; inclusive range threshold.
"""
import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal

def parse_time(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('timezone_required')
    return t.astimezone(timezone.utc)

def replay(rows, *, threshold=Decimal('1.0'), max_spread=Decimal('0.50'),
           cooldown_seconds=120, ai_latency_seconds=3, max_age_seconds=10,
           estimated_cost_per_call_usd=Decimal('0')):
    """Count window candidates and theoretical freshness with synthetic latency.

    Assumes a new quote exactly at window close, and AI latency fixed to the
    configured value. NOT measured real end-to-end latency or profitability.
    """
    buckets = defaultdict(list)
    count = 0
    for row in rows:
        if row['symbol'] != 'XAUUSD':
            continue
        count += 1
        ts = parse_time(row['event_time'])
        bid, ask = Decimal(str(row['bid'])), Decimal(str(row['ask']))
        if not (bid.is_finite() and ask.is_finite() and 0 < bid < ask):
            continue
        bucket = int(ts.timestamp()) // 30 * 30
        buckets[bucket].append(((bid + ask) / 2, ask - bid))
    candidates = []
    for bucket in sorted(buckets):
        values = buckets[bucket]
        mids, spreads = zip(*values)
        rng = max(mids) - min(mids)
        if rng >= threshold and max(spreads) <= max_spread:
            candidates.append({'window_start': datetime.fromtimestamp(bucket, timezone.utc).isoformat(),
                               'range_points': str(rng), 'max_spread': str(max(spreads)),
                               'ticks': len(values), 'bucket': bucket})
    selected = []
    last = None
    for item in candidates:
        if last is None or item['bucket'] - last >= cooldown_seconds:
            selected.append(item)
            last = item['bucket']
    valid_at_assumed_latency = len(selected) if 0 <= ai_latency_seconds <= max_age_seconds else 0
    return {
        'input_ticks': count,
        'total_windows': len(buckets),
        'candidate_windows': len(candidates),
        'after_cooldown': len(selected),
        'estimated_ai_calls': len(selected),
        'estimated_cost_usd': str(estimated_cost_per_call_usd * len(selected)),
        'assumed_latency_seconds': ai_latency_seconds,
        'theoretical_freshness_pass': valid_at_assumed_latency,
        'theoretical_freshness_reject': len(selected) - valid_at_assumed_latency,
        'note': 'Simulated latency only. No agent invoked, no order executed, no real fills, no returns.'
    }

def main():
    p = argparse.ArgumentParser(description='Offline XAUUSD replay. No broker/LLM/network.')
    p.add_argument('csv_path')
    p.add_argument('--threshold', type=Decimal, default=Decimal('1.0'))
    p.add_argument('--max-spread', type=Decimal, default=Decimal('0.50'))
    p.add_argument('--cooldown', type=int, default=120)
    p.add_argument('--latency', type=float, default=3)
    p.add_argument('--max-age', type=float, default=10)
    p.add_argument('--cost-per-call', type=Decimal, default=Decimal('0'))
    args = p.parse_args()
    if args.cooldown < 0 or args.latency < 0 or args.max_age < 0 or args.cost_per_call < 0:
        p.error('cooldown, latency, max-age and cost-per-call must be nonnegative')
    with open(args.csv_path, newline='', encoding='utf-8') as f:
        result = replay(csv.DictReader(f), threshold=args.threshold,
                        max_spread=args.max_spread, cooldown_seconds=args.cooldown,
                        ai_latency_seconds=args.latency, max_age_seconds=args.max_age,
                        estimated_cost_per_call_usd=args.cost_per_call)
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()

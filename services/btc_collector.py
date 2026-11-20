"""Public BTCUSDT spot trade recorder: Binance + Bybit. No trading/auth.

Usage: python -m services.btc_collector --output data/btc --duration-hours 72
Run on a host which remains online. Writes one JSONL file per UTC day/venue.
"""
import argparse
import asyncio
import json
import logging
import signal
from datetime import datetime, timezone
from pathlib import Path
from time import time

BINANCE = 'wss://stream.binance.com:9443/ws/btcusdt@trade'
BYBIT = 'wss://stream.bybit.com/v5/public/spot'
LOG = logging.getLogger('btc_collector')


def normalize_binance(msg, received_ms):
    if msg.get('e') != 'trade' or msg.get('s') != 'BTCUSDT':
        return []
    return [dict(venue='binance_spot', symbol='BTCUSDT', trade_id=str(msg['t']),
                 timestamp_ms=int(msg['T']), received_ms=received_ms,
                 price=str(msg['p']), qty=str(msg['q']),
                 taker_side='sell' if msg['m'] else 'buy')]


def normalize_bybit(msg, received_ms):
    if msg.get('topic') != 'publicTrade.BTCUSDT':
        return []
    rows = []
    for t in msg.get('data', []):
        if t.get('s') != 'BTCUSDT':
            continue
        rows.append(dict(venue='bybit_spot', symbol='BTCUSDT',
                         trade_id=str(t['i']), timestamp_ms=int(t['T']),
                         received_ms=received_ms, price=str(t['p']),
                         qty=str(t['v']), taker_side=t['S'].lower()))
    return rows


class Sink:
    def __init__(self, output):
        self.root = Path(output)
        self.root.mkdir(parents=True, exist_ok=True)
        self.handles = {}
        self.counts = {}

    def write(self, row):
        day = datetime.fromtimestamp(row['timestamp_ms'] / 1000, timezone.utc).strftime('%Y-%m-%d')
        key = (row['venue'], day)
        if key not in self.handles:
            path = self.root / f'{row["venue"]}_{day}.jsonl'
            self.handles[key] = open(path, 'a', encoding='utf-8', buffering=1)
        self.handles[key].write(json.dumps(row, separators=(',', ':')) + '\n')
        self.counts[row['venue']] = self.counts.get(row['venue'], 0) + 1

    def close(self):
        for h in self.handles.values():
            h.close()


async def collect(venue, sink, stop, *, url, parser):
    import websockets
    retry = 1
    while not stop.is_set():
        try:
            async with websockets.connect(url, ping_interval=20, ping_timeout=20,
                                          max_queue=256, open_timeout=15) as ws:
                LOG.info('%s connected', venue)
                if venue == 'bybit_spot':
                    await ws.send(json.dumps({'op': 'subscribe', 'args': ['publicTrade.BTCUSDT']}))
                retry = 1
                while not stop.is_set():
                    try:
                        raw = await asyncio.wait_for(ws.recv(), timeout=35)
                    except asyncio.TimeoutError:
                        if venue == 'bybit_spot':
                            await ws.send(json.dumps({'op': 'ping'}))
                        continue
                    received_ms = int(time() * 1000)
                    msg = json.loads(raw)
                    if 'topic' not in msg and 'e' not in msg:
                        continue
                    for row in parser(msg, received_ms):
                        sink.write(row)
        except (OSError, TimeoutError, websockets.exceptions.WebSocketException,
                ValueError, KeyError) as exc:
            LOG.warning('%s disconnected: %s; retry in %ss (data gap possible)', venue, exc, retry)
            try:
                await asyncio.wait_for(stop.wait(), retry)
            except asyncio.TimeoutError:
                pass
            retry = min(retry * 2, 60)


async def run(output, duration_hours):
    sink, stop = Sink(output), asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop.set)
        except NotImplementedError:
            pass
    tasks = [asyncio.create_task(collect('binance_spot', sink, stop, url=BINANCE, parser=normalize_binance)),
             asyncio.create_task(collect('bybit_spot', sink, stop, url=BYBIT, parser=normalize_bybit))]
    try:
        if duration_hours > 0:
            try:
                await asyncio.wait_for(stop.wait(), duration_hours * 3600)
            except asyncio.TimeoutError:
                pass
        else:
            await stop.wait()
    finally:
        stop.set()
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        sink.close()
        LOG.info('finished: %s', sink.counts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', default='data/btc')
    ap.add_argument('--duration-hours', type=float, default=72,
                    help='0 = until Ctrl-C, default = 72 hours')
    args = ap.parse_args()
    if args.duration_hours < 0:
        ap.error('--duration-hours must be nonnegative')
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    asyncio.run(run(args.output, args.duration_hours))

if __name__ == '__main__':
    main()

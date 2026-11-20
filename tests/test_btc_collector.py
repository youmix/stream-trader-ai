import tempfile
import unittest
from pathlib import Path
from services.btc_collector import normalize_binance, normalize_bybit, Sink

class TestNormalization(unittest.TestCase):
    def test_binance(self):
        m = {'e': 'trade', 's': 'BTCUSDT', 't': 123, 'T': 1700000000000,
             'p': '90000.10', 'q': '0.012', 'm': True}
        r = normalize_binance(m, 1700000000100)
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]['taker_side'], 'sell')
        self.assertEqual(r[0]['trade_id'], '123')
        self.assertEqual(r[0]['price'], '90000.10')

    def test_binance_ignores_non_trade(self):
        self.assertEqual(normalize_binance({'e': 'aggTrade', 's': 'BTCUSDT'}, 0), [])

    def test_bybit_batch(self):
        m = {'topic': 'publicTrade.BTCUSDT', 'data': [
            {'s': 'BTCUSDT', 'i': 'x', 'T': 1700000000000, 'p': '90000', 'v': '0.1', 'S': 'Buy'},
            {'s': 'BTCUSDT', 'i': 'y', 'T': 1700000000001, 'p': '90001', 'v': '0.2', 'S': 'Sell'}]}
        r = normalize_bybit(m, 1700000000100)
        self.assertEqual([x['taker_side'] for x in r], ['buy', 'sell'])
        self.assertEqual(len(r), 2)

    def test_sink_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            sink = Sink(tmp)
            sink.write({'venue': 'binance_spot', 'timestamp_ms': 1700000000000, 'price': '1'})
            sink.close()
            files = list(Path(tmp).glob('*.jsonl'))
            self.assertEqual(len(files), 1)
            self.assertIn('"price":"1"', files[0].read_text())

if __name__ == '__main__':
    unittest.main()

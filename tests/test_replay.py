import unittest
from decimal import Decimal
from research.replay import replay

def tick(s, bid, ask=None):
    return {'event_time': '2026-11-20T05:%02d:%02dZ' % (s // 60, s % 60),
            'symbol': 'XAUUSD', 'bid': str(bid), 'ask': str(ask if ask is not None else Decimal(str(bid)) + Decimal('0.2'))}

class ReplayTests(unittest.TestCase):
    def test_candidate_count_and_cooldown(self):
        rows = [tick(0, 4000), tick(20, 4002), tick(30, 4003),
                tick(48, 4005), tick(60, 4006), tick(78, 4008)]
        r = replay(rows, cooldown_seconds=60)
        self.assertEqual(r['candidate_windows'], 3)
        self.assertEqual(r['after_cooldown'], 2)
    def test_spread_filters_candidate(self):
        r = replay([tick(0, 4000), tick(20, 4002, 4003)])
        self.assertEqual(r['candidate_windows'], 0)
    def test_latency_expiration_sensitivity(self):
        rows = [tick(0, 4000), tick(20, 4002)]
        r = replay(rows, ai_latency_seconds=12, max_age_seconds=10)
        self.assertEqual(r['theoretical_freshness_reject'], 1)
    def test_estimated_cost(self):
        rows = [tick(0, 4000), tick(20, 4002)]
        r = replay(rows, estimated_cost_per_call_usd=Decimal('0.01'))
        self.assertEqual(r['estimated_cost_usd'], '0.01')
    def test_no_trade_signal_claim(self):
        r = replay([tick(0, 4000), tick(20, 4002)])
        self.assertIn('No agent invoked', r['note'])

if __name__ == '__main__':
    unittest.main()

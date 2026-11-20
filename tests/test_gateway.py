import unittest
from datetime import datetime, timezone
from services.decision_gateway import validate_decision

NOW = datetime(2026, 11, 20, 5, 0, 5, tzinfo=timezone.utc)
DECISION = {'decision_id': 'test-001', 'symbol': 'XAUUSD', 'decision': 'LONG', 'stop_loss': 3998, 'expires_at': '2026-11-20T05:00:10Z'}
MARKET = {'environment': 'DEMO', 'symbol': 'XAUUSD', 'bid': 4000.12, 'ask': 4000.25, 'asof': '2026-11-20T05:00:00Z', 'feed_healthy': True, 'position_open': False, 'pending_order': False}

class TestDecisionGateway(unittest.TestCase):
    def test_normal_candidate(self):
        self.assertEqual(validate_decision(DECISION, MARKET, now=NOW), (True, 'validated_candidate_only'))
    def test_live_blocked(self):
        self.assertEqual(validate_decision(DECISION, {**MARKET, 'environment': 'LIVE'}, now=NOW)[1], 'demo_only')
    def test_spread_blocked(self):
        self.assertEqual(validate_decision(DECISION, {**MARKET, 'ask': 4002}, now=NOW)[1], 'spread_too_wide')
    def test_stale_blocked(self):
        self.assertEqual(validate_decision(DECISION, {**MARKET, 'asof': '2026-11-20T04:59:00Z'}, now=NOW)[1], 'stale_or_expired')
    def test_expired_blocked(self):
        self.assertEqual(validate_decision({**DECISION, 'expires_at': '2026-11-20T05:00:04Z'}, MARKET, now=NOW)[1], 'stale_or_expired')
    def test_stop_blocked(self):
        self.assertEqual(validate_decision({**DECISION, 'stop_loss': 4001}, MARKET, now=NOW)[1], 'invalid_stop')
    def test_pending_order_blocked(self):
        self.assertEqual(validate_decision(DECISION, {**MARKET, 'pending_order': True}, now=NOW)[1], 'already_exposed')
    def test_unsafe_feed_blocked(self):
        self.assertEqual(validate_decision(DECISION, {**MARKET, 'feed_healthy': False}, now=NOW)[1], 'unhealthy_feed')
    def test_kill_switch_blocked(self):
        self.assertEqual(validate_decision(DECISION, {**MARKET, 'kill_switch': True}, now=NOW)[1], 'risk_block')
    def test_short_stop(self):
        d = {**DECISION, 'decision': 'SHORT', 'stop_loss': 4005}
        self.assertTrue(validate_decision(d, MARKET, now=NOW)[0])
    def test_invalid_bid(self):
        self.assertEqual(validate_decision(DECISION, {**MARKET, 'bid': 'NaN'}, now=NOW)[1], 'bad_quote')
    def test_wait_no_entry(self):
        self.assertEqual(validate_decision({'decision': 'WAIT'}, MARKET, now=NOW), (True, 'non_entry'))

if __name__ == '__main__':
    unittest.main()

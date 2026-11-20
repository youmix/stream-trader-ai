import unittest
from datetime import datetime, timezone
from services.decision_gateway import validate_decision

NOW = datetime(2026, 11, 20, 5, 0, 5, tzinfo=timezone.utc)
DECISION = {'decision_id': 'test-001', 'symbol': 'XAUUSD', 'decision': 'LONG', 'stop_loss': 3998, 'expires_at': '2026-11-20T05:00:10Z'}
MARKET = {'environment': 'DEMO', 'symbol': 'XAUUSD', 'bid': 4000.12, 'ask': 4000.25,
          'asof': '2026-11-20T05:00:00Z', 'feed_healthy': True,
          'position_open': False, 'pending_order': False, 'kill_switch': False,
          'news_blackout': False, 'daily_loss_limit_hit': False}

class TestDecisionGateway(unittest.TestCase):
    def check(self, expected, d=DECISION, m=MARKET):
        self.assertEqual(validate_decision(d, m, now=NOW)[1], expected)

    def test_normal_candidate(self): self.check('validated_candidate_only')
    def test_live_blocked(self): self.check('demo_only', m={**MARKET, 'environment': 'LIVE'})
    def test_spread_blocked(self): self.check('spread_too_wide', m={**MARKET, 'ask': 4002})
    def test_stale_blocked(self): self.check('stale_or_expired', m={**MARKET, 'asof': '2026-11-20T04:59:00Z'})
    def test_expired_blocked(self): self.check('stale_or_expired', d={**DECISION, 'expires_at': '2026-11-20T05:00:04Z'})
    def test_stop_blocked(self): self.check('invalid_stop', d={**DECISION, 'stop_loss': 4001})
    def test_pending_order_blocked(self): self.check('already_exposed', m={**MARKET, 'pending_order': True})
    def test_unsafe_feed_blocked(self): self.check('unhealthy_feed', m={**MARKET, 'feed_healthy': False})
    def test_kill_switch_blocked(self): self.check('risk_block', m={**MARKET, 'kill_switch': True})
    def test_short_stop(self): self.check('validated_candidate_only', d={**DECISION, 'decision': 'SHORT', 'stop_loss': 4005})
    def test_invalid_bid(self): self.check('bad_quote', m={**MARKET, 'bid': 'NaN'})
    def test_wait_no_entry(self): self.check('non_entry', d={'decision': 'WAIT'})
    def test_missing_flag_rejected(self):
        m = MARKET.copy()
        del m['daily_loss_limit_hit']
        self.check('missing_or_invalid_risk_state', m=m)
    def test_nonboolean_flag_rejected(self): self.check('missing_or_invalid_risk_state', m={**MARKET, 'kill_switch': 'false'})
    def test_news_blackout(self): self.check('risk_block', m={**MARKET, 'news_blackout': True})
    def test_loss_limit(self): self.check('risk_block', m={**MARKET, 'daily_loss_limit_hit': True})
    def test_future_quote(self): self.check('stale_or_expired', m={**MARKET, 'asof': '2026-11-20T05:00:06Z'})
    def test_missing_id(self): self.check('missing_id', d={**DECISION, 'decision_id': ''})
    def test_invalid_stop_nan(self): self.check('invalid_stop', d={**DECISION, 'stop_loss': 'NaN'})
    def test_missing_asof(self):
        m = MARKET.copy(); del m['asof']
        self.check('invalid_payload', m=m)

if __name__ == '__main__':
    unittest.main()

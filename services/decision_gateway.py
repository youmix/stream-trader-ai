"""Pure validation layer. No broker connectivity or trading side effects."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Mapping

VALID_DECISIONS = {"LONG", "SHORT", "WAIT", "HOLD", "EXIT"}

@dataclass(frozen=True)
class RiskConfig:
    max_spread: Decimal = Decimal('0.50')
    max_age_seconds: int = 10
    max_risk_fraction: Decimal = Decimal('0.0025')


def validate_decision(decision: Mapping, market: Mapping, *, now: datetime, config: RiskConfig = RiskConfig()) -> tuple[bool, str]:
    """Fail closed. This function does NOT authorize or place an order."""
    try:
        if decision.get('decision') not in VALID_DECISIONS:
            return False, 'invalid_decision'
        if decision.get('decision') not in {'LONG', 'SHORT'}:
            return True, 'non_entry'
        if market.get('environment') != 'DEMO':
            return False, 'demo_only'
        if market.get('symbol') != 'XAUUSD' or decision.get('symbol') != 'XAUUSD':
            return False, 'symbol_mismatch'
        if not market.get('feed_healthy', False):
            return False, 'unhealthy_feed'
        if market.get('position_open') or market.get('pending_order'):
            return False, 'already_exposed'
        if market.get('kill_switch') or market.get('news_blackout') or market.get('daily_loss_limit_hit'):
            return False, 'risk_block'
        bid, ask = Decimal(str(market['bid'])), Decimal(str(market['ask']))
        if not bid.is_finite() or not ask.is_finite() or bid <= 0 or ask <= bid:
            return False, 'bad_quote'
        if ask - bid > config.max_spread:
            return False, 'spread_too_wide'
        asof = datetime.fromisoformat(market['asof'].replace('Z', '+00:00'))
        expires = datetime.fromisoformat(decision['expires_at'].replace('Z', '+00:00'))
        if asof.tzinfo is None or expires.tzinfo is None or now.tzinfo is None:
            return False, 'timezone_required'
        age = (now - asof).total_seconds()
        if age < 0 or age > config.max_age_seconds or now >= expires:
            return False, 'stale_or_expired'
        stop = Decimal(str(decision['stop_loss']))
        if not stop.is_finite() or (decision['decision'] == 'LONG' and stop >= bid) or (decision['decision'] == 'SHORT' and stop <= ask):
            return False, 'invalid_stop'
        if not decision.get('decision_id'):
            return False, 'missing_id'
        # Idempotency and actual account risk are checked by the order executor, not here.
        return True, 'validated_candidate_only'
    except (KeyError, TypeError, ValueError, InvalidOperation, OverflowError):
        return False, 'invalid_payload'

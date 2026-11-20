"""Fail-closed, offline candidate validation. Never places or authorizes orders."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Mapping

VALID_DECISIONS = {"LONG", "SHORT", "WAIT", "HOLD", "EXIT"}
REQUIRED_RISK_FLAGS = ("position_open", "pending_order", "kill_switch", "news_blackout", "daily_loss_limit_hit")

@dataclass(frozen=True)
class RiskConfig:
    max_spread: Decimal = Decimal("0.50")  # Example only; not calibrated for XAUUSD
    max_age_seconds: int = 10
    max_risk_fraction: Decimal = Decimal("0.0025")  # Reserved for future sizing; NOT enforced here


def validate_decision(decision: Mapping, market: Mapping, *, now: datetime,
                      config: RiskConfig = RiskConfig()) -> tuple[bool, str]:
    """Returns candidate validation, NOT permission to send an order."""
    try:
        action = decision.get("decision")
        if action not in VALID_DECISIONS:
            return False, "invalid_decision"
        if action not in {"LONG", "SHORT"}:
            return True, "non_entry"
        if market.get("environment") != "DEMO":
            return False, "demo_only"
        if market.get("symbol") != "XAUUSD" or decision.get("symbol") != "XAUUSD":
            return False, "symbol_mismatch"
        if market.get("feed_healthy") is not True:
            return False, "unhealthy_feed"
        if any(type(market.get(k)) is not bool for k in REQUIRED_RISK_FLAGS):
            return False, "missing_or_invalid_risk_state"
        if market["position_open"] or market["pending_order"]:
            return False, "already_exposed"
        if any(market[k] for k in ("kill_switch", "news_blackout", "daily_loss_limit_hit")):
            return False, "risk_block"
        bid, ask = Decimal(str(market["bid"])), Decimal(str(market["ask"]))
        if not bid.is_finite() or not ask.is_finite() or bid <= 0 or ask <= bid:
            return False, "bad_quote"
        if ask - bid > config.max_spread:
            return False, "spread_too_wide"
        asof = datetime.fromisoformat(market["asof"].replace("Z", "+00:00"))
        expires = datetime.fromisoformat(decision["expires_at"].replace("Z", "+00:00"))
        if now.tzinfo is None or asof.tzinfo is None or expires.tzinfo is None:
            return False, "timezone_required"
        age = (now - asof).total_seconds()
        if age < 0 or age > config.max_age_seconds or now >= expires:
            return False, "stale_or_expired"
        stop = Decimal(str(decision["stop_loss"]))
        if not stop.is_finite() or (action == "LONG" and stop >= bid) or (action == "SHORT" and stop <= ask):
            return False, "invalid_stop"
        if not isinstance(decision.get("decision_id"), str) or not decision["decision_id"].strip():
            return False, "missing_id"
        # No account state, broker reconciliation, idempotency, sizing or order execution here.
        return True, "validated_candidate_only"
    except (KeyError, TypeError, ValueError, InvalidOperation, OverflowError, AttributeError):
        return False, "invalid_payload"

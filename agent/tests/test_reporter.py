"""Tests for reporter.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import date, timedelta
from reporter import renewal_narrative, spend_narrative, utilization_narrative, monthly_summary

REF = date(2026, 6, 1)


def _contract(days_out=45, variance_pct=0.15, util=0.60, seats=10, waste=4800, annual=12000):
    return {
        "vendor": "TestCo", "product": "Platform", "annual_value": annual,
        "auto_renew": True, "notice_days": 30,
        "renewal_date": REF + timedelta(days=days_out),
        "days_to_renewal": days_out,
        "latest_variance_pct": variance_pct,
        "spend_trend": "up",
        "ytd_variance": variance_pct * annual,
        "current_utilization_rate": util,
        "wasted_seats": seats - round(seats * util),
        "annual_waste_cost": waste,
        "monthly": [],
    }


def test_renewal_narrative_mentions_vendor():
    n = renewal_narrative(_contract(days_out=5), days=5)
    assert "TestCo" in n


def test_renewal_narrative_mentions_days():
    n = renewal_narrative(_contract(days_out=5), days=5)
    # ≤7 days renders as "immediately", not the number
    assert "immediately" in n or "5" in n


def test_renewal_narrative_auto_renew_warning():
    n = renewal_narrative(_contract(days_out=5), days=5)
    assert "auto-renew" in n.lower() or "cancel" in n.lower()


def test_spend_narrative_mentions_direction():
    n = spend_narrative(_contract(variance_pct=0.22))
    assert "over" in n.lower()


def test_spend_narrative_underspend():
    n = spend_narrative(_contract(variance_pct=-0.10))
    assert "under" in n.lower()


def test_utilization_narrative_mentions_waste():
    n = utilization_narrative(_contract(util=0.40, waste=6000))
    assert "$6,000" in n or "6000" in n


def test_monthly_summary_has_keys():
    contracts = [_contract()]
    s = monthly_summary(contracts, REF)
    for key in ["total_vendors", "monthly_forecast", "monthly_actual", "narrative"]:
        assert key in s, f"Missing key: {key}"


def test_monthly_summary_empty():
    assert monthly_summary([]) == {}


def test_monthly_summary_vendor_count():
    contracts = [_contract(), _contract(), _contract()]
    s = monthly_summary(contracts, REF)
    assert s["total_vendors"] == 3


def test_renewal_narrative_no_warning_when_text_no():
    c = _contract(days_out=5)
    c["auto_renew"] = "No"
    n = renewal_narrative(c, days=5)
    assert "auto-renews" not in n.lower()


if __name__ == "__main__":
    tests = [test_renewal_narrative_mentions_vendor, test_renewal_narrative_mentions_days,
             test_renewal_narrative_auto_renew_warning, test_spend_narrative_mentions_direction,
             test_spend_narrative_underspend, test_utilization_narrative_mentions_waste,
             test_monthly_summary_has_keys, test_monthly_summary_empty,
             test_monthly_summary_vendor_count, test_renewal_narrative_no_warning_when_text_no]
    passed = 0
    for t in tests:
        try:
            t(); print(f"  ✓ {t.__name__}"); passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")

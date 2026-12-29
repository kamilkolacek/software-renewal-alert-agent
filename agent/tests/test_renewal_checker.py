"""Tests for renewal_checker.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import date, timedelta
from renewal_checker import RenewalChecker

REF = date(2026, 6, 1)
checker = RenewalChecker(REF)


def _contract(days_out: int, auto: bool = False, notice: int = 30):
    return {
        "contract_id": "TEST001",
        "vendor": "TestVendor",
        "product": "TestProduct",
        "renewal_date": REF + timedelta(days=days_out),
        "auto_renew": auto,
        "notice_days": notice,
        "annual_value": 10000,
    }


def test_days_to_renewal_correct():
    c = _contract(45)
    assert checker.days_to_renewal(c) == 45


def test_days_to_renewal_zero():
    c = _contract(0)
    assert checker.days_to_renewal(c) == 0


def test_severity_critical():
    assert checker.renewal_severity(_contract(3)) == "CRITICAL"


def test_severity_high():
    assert checker.renewal_severity(_contract(20)) == "HIGH"


def test_severity_medium():
    assert checker.renewal_severity(_contract(50)) == "MEDIUM"


def test_severity_low():
    assert checker.renewal_severity(_contract(80)) == "LOW"


def test_severity_none_beyond_90():
    assert checker.renewal_severity(_contract(120)) is None


def test_auto_renew_risk_true():
    c = _contract(15, auto=True, notice=30)
    assert checker.auto_renew_risk(c) is True


def test_auto_renew_risk_false_no_auto():
    c = _contract(15, auto=False, notice=30)
    assert checker.auto_renew_risk(c) is False


def test_upcoming_sorted_by_urgency():
    contracts = [_contract(80), _contract(5), _contract(30)]
    result = checker.upcoming(contracts)
    days = [c["days_to_renewal"] for c in result]
    assert days == sorted(days)


def test_auto_renew_risk_text_no_is_false():
    # The register stores the flag as text; "No" must not count as auto-renew.
    c = _contract(15, notice=30)
    c["auto_renew"] = "No"
    assert checker.auto_renew_risk(c) is False


def test_auto_renew_risk_text_yes_is_true():
    c = _contract(15, notice=30)
    c["auto_renew"] = "Yes"
    assert checker.auto_renew_risk(c) is True


if __name__ == "__main__":
    tests = [test_days_to_renewal_correct, test_days_to_renewal_zero,
             test_severity_critical, test_severity_high, test_severity_medium,
             test_severity_low, test_severity_none_beyond_90,
             test_auto_renew_risk_true, test_auto_renew_risk_false_no_auto,
             test_upcoming_sorted_by_urgency,
             test_auto_renew_risk_text_no_is_false, test_auto_renew_risk_text_yes_is_true]
    passed = 0
    for t in tests:
        try:
            t(); print(f"  ✓ {t.__name__}"); passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")

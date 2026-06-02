"""Tests for spend_analyzer.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spend_analyzer import SpendAnalyzer

analyzer = SpendAnalyzer()


def _contract_with_monthly(forecasts, actuals):
    monthly = [
        {"budget_forecast": f, "actual_spend": a,
         "variance": round(a - f, 2),
         "variance_pct": round((a - f) / f, 4) if f else 0}
        for f, a in zip(forecasts, actuals)
    ]
    return {"vendor": "Test", "product": "Prod", "monthly": monthly}


def test_variance_pct_overspend():
    c = _contract_with_monthly([1000], [1250])
    assert abs(analyzer.variance_pct(c) - 0.25) < 0.001


def test_variance_pct_underspend():
    c = _contract_with_monthly([1000], [900])
    assert abs(analyzer.variance_pct(c) - (-0.10)) < 0.001


def test_variance_severity_critical():
    c = _contract_with_monthly([1000], [1350])
    assert analyzer.variance_severity(c) == "CRITICAL"


def test_variance_severity_high():
    c = _contract_with_monthly([1000], [1250])
    assert analyzer.variance_severity(c) == "HIGH"


def test_variance_severity_medium():
    c = _contract_with_monthly([1000], [1150])
    assert analyzer.variance_severity(c) == "MEDIUM"


def test_variance_severity_none_on_budget():
    c = _contract_with_monthly([1000], [1020])
    assert analyzer.variance_severity(c) is None


def test_ytd_variance():
    c = _contract_with_monthly([1000, 1000, 1000], [1100, 1100, 1100])
    assert abs(analyzer.ytd_variance(c) - 300) < 0.01


def test_trend_up():
    c = _contract_with_monthly([1]*3, [800, 900, 1000])
    assert analyzer.trend_direction(c) == "up"


def test_trend_down():
    c = _contract_with_monthly([1]*3, [1000, 900, 800])
    assert analyzer.trend_direction(c) == "down"


def test_no_monthly_returns_none():
    c = {"vendor": "X", "product": "Y", "monthly": []}
    assert analyzer.variance_pct(c) is None


if __name__ == "__main__":
    tests = [test_variance_pct_overspend, test_variance_pct_underspend,
             test_variance_severity_critical, test_variance_severity_high,
             test_variance_severity_medium, test_variance_severity_none_on_budget,
             test_ytd_variance, test_trend_up, test_trend_down, test_no_monthly_returns_none]
    passed = 0
    for t in tests:
        try:
            t(); print(f"  ✓ {t.__name__}"); passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")

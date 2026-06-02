"""Tests for utilization_tracker.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utilization_tracker import UtilizationTracker

tracker = UtilizationTracker()


def _contract(seats_purchased, seats_active, seat_cost=50):
    return {
        "vendor": "Test", "product": "Prod",
        "seats_purchased": seats_purchased,
        "seat_cost_monthly": seat_cost,
        "monthly": [{"seats_active": seats_active, "utilization_rate": seats_active / seats_purchased
                      if seats_purchased else 1.0}],
    }


def test_utilization_rate_full():
    c = _contract(10, 10)
    assert abs(tracker.utilization_rate(c) - 1.0) < 0.001


def test_utilization_rate_half():
    c = _contract(10, 5)
    assert abs(tracker.utilization_rate(c) - 0.5) < 0.001


def test_severity_critical():
    c = _contract(10, 2)  # 20%
    assert tracker.utilization_severity(c) == "CRITICAL"


def test_severity_high():
    c = _contract(10, 4)  # 40%
    assert tracker.utilization_severity(c) == "HIGH"


def test_severity_medium():
    c = _contract(10, 6)  # 60%
    assert tracker.utilization_severity(c) == "MEDIUM"


def test_severity_none_above_80():
    c = _contract(10, 9)  # 90%
    assert tracker.utilization_severity(c) is None


def test_wasted_seats():
    c = _contract(10, 6)
    assert tracker.wasted_seats(c) == 4


def test_monthly_waste_cost():
    c = _contract(10, 6, seat_cost=100)
    assert abs(tracker.monthly_waste_cost(c) - 400) < 0.01


def test_annual_waste_cost():
    c = _contract(10, 6, seat_cost=100)
    assert abs(tracker.annual_waste_cost(c) - 4800) < 0.01


def test_flat_license_no_severity():
    c = _contract(1, 1)  # flat license — no per-seat waste
    assert tracker.utilization_severity(c) is None


if __name__ == "__main__":
    tests = [test_utilization_rate_full, test_utilization_rate_half,
             test_severity_critical, test_severity_high, test_severity_medium,
             test_severity_none_above_80, test_wasted_seats,
             test_monthly_waste_cost, test_annual_waste_cost, test_flat_license_no_severity]
    passed = 0
    for t in tests:
        try:
            t(); print(f"  ✓ {t.__name__}"); passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")

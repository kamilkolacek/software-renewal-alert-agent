"""Tests for forecaster.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from forecaster import Forecaster

fc = Forecaster(trailing_months=6)


def _contract(actuals):
    monthly = [{"actual_spend": a, "budget_forecast": a * 0.95} for a in actuals]
    return {"vendor": "Test", "product": "Prod", "monthly": monthly}


def test_forecast_length():
    c = _contract([1000] * 12)
    result = fc.forecast_contract(c, months_ahead=6)
    assert len(result) == 6


def test_flat_spend_stays_flat():
    c = _contract([1000] * 12)
    result = fc.forecast_contract(c, months_ahead=3)
    for v in result:
        assert abs(v - 1000) < 50, f"Expected ~1000, got {v}"


def test_growing_spend_trends_up():
    c = _contract([800, 850, 900, 950, 1000, 1050, 1100])
    result = fc.forecast_contract(c, months_ahead=3)
    assert result[2] > result[0], "Growing spend should forecast higher values"


def test_no_negative_forecasts():
    c = _contract([1000, 900, 800, 700, 600, 500])
    result = fc.forecast_contract(c, months_ahead=6)
    assert all(v >= 0 for v in result), "Forecasts must not go negative"


def test_empty_contract_returns_zeros():
    c = {"vendor": "X", "product": "Y", "monthly": []}
    result = fc.forecast_contract(c, months_ahead=3)
    assert result == [0.0, 0.0, 0.0]


def test_portfolio_returns_three_bands():
    contracts = [_contract([1000 + i * 50] * 8) for i in range(5)]
    p10, p50, p90 = fc.forecast_portfolio(contracts, months_ahead=3)
    assert len(p10) == len(p50) == len(p90) == 3


def test_portfolio_bands_ordered():
    contracts = [_contract([1000] * 8) for _ in range(10)]
    p10, p50, p90 = fc.forecast_portfolio(contracts, months_ahead=6)
    for i in range(6):
        assert p10[i] <= p50[i] <= p90[i], f"Month {i}: bands out of order"


if __name__ == "__main__":
    tests = [test_forecast_length, test_flat_spend_stays_flat,
             test_growing_spend_trends_up, test_no_negative_forecasts,
             test_empty_contract_returns_zeros, test_portfolio_returns_three_bands,
             test_portfolio_bands_ordered]
    passed = 0
    for t in tests:
        try:
            t(); print(f"  ✓ {t.__name__}"); passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")

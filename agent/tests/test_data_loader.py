"""Tests for data_loader.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data_loader import DataLoader

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../data/software_contracts.xlsx")
loader = DataLoader(DATA_PATH)
contracts = loader.load()


def test_loads_contracts():
    assert len(contracts) > 0, "Should load at least one contract"


def test_contract_count():
    assert len(contracts) == 84, f"Expected 84 contracts, got {len(contracts)}"


def test_required_fields_present():
    required = {"contract_id", "vendor", "product", "category", "annual_value",
                "renewal_date", "seats_purchased", "auto_renew"}
    for c in contracts[:5]:
        missing = required - set(c.keys())
        assert not missing, f"Missing fields: {missing}"


def test_monthly_data_attached():
    for c in contracts[:5]:
        assert "monthly" in c, f"{c['vendor']} has no monthly data"
        assert len(c["monthly"]) == 24, f"{c['vendor']} should have 24 months"


def test_monthly_has_required_fields():
    m = contracts[0]["monthly"][0]
    for field in ("budget_forecast", "actual_spend", "variance_pct", "utilization_rate"):
        assert field in m, f"Monthly row missing: {field}"


def test_total_monthly_rows():
    total = sum(len(c.get("monthly", [])) for c in contracts)
    assert total == 2016, f"Expected 2016 monthly rows, got {total}"


if __name__ == "__main__":
    tests = [test_loads_contracts, test_contract_count, test_required_fields_present,
             test_monthly_data_attached, test_monthly_has_required_fields, test_total_monthly_rows]
    passed = 0
    for t in tests:
        try:
            t(); print(f"  ✓ {t.__name__}"); passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")

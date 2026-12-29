"""Tests for data_loader.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data_loader import DataLoader, parse_flag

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


def test_parse_flag_text_forms():
    for v in ("Yes", "yes", " YES ", "Y", "y", "True", "true", "T", "1", "on"):
        assert parse_flag(v) is True, f"{v!r} should read as True"
    for v in ("No", "no", " NO ", "N", "n", "False", "false", "F", "0", "off", "", "  "):
        assert parse_flag(v) is False, f"{v!r} should read as False"


def test_parse_flag_non_text():
    assert parse_flag(True) is True and parse_flag(False) is False
    assert parse_flag(1) is True and parse_flag(0) is False
    assert parse_flag(None) is False


def test_parse_flag_rejects_unknown_text():
    for v in ("maybe", "Yes please", "N/A"):
        try:
            parse_flag(v)
        except ValueError:
            continue
        raise AssertionError(f"{v!r} should raise ValueError")


def test_auto_renew_loaded_as_bool_matching_register():
    import openpyxl
    ws = openpyxl.load_workbook(DATA_PATH, data_only=True)["Contracts"]
    headers = [c.value for c in ws[1]]
    raw = {r[headers.index("contract_id")]: r[headers.index("auto_renew")]
           for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None}
    for c in contracts:
        assert isinstance(c["auto_renew"], bool), f"{c['contract_id']} auto_renew not a bool"
        assert c["auto_renew"] == (raw[c["contract_id"]] == "Yes"), f"{c['contract_id']} flag mismatch"
    assert sum(c["auto_renew"] for c in contracts) == 50
    assert sum(not c["auto_renew"] for c in contracts) == 34


if __name__ == "__main__":
    tests = [test_loads_contracts, test_contract_count, test_required_fields_present,
             test_monthly_data_attached, test_monthly_has_required_fields, test_total_monthly_rows,
             test_parse_flag_text_forms, test_parse_flag_non_text, test_parse_flag_rejects_unknown_text,
             test_auto_renew_loaded_as_bool_matching_register]
    passed = 0
    for t in tests:
        try:
            t(); print(f"  ✓ {t.__name__}"); passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")

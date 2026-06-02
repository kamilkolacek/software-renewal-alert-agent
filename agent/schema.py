"""Schema validation for software_contracts.xlsx."""
import sys
import os

REQUIRED_SHEETS = {"Contracts", "Monthly_Spend"}

REQUIRED_CONTRACT_FIELDS = {
    "contract_id", "vendor", "product", "category", "department", "owner",
    "seats_purchased", "seat_cost_monthly", "contract_start", "contract_end",
    "renewal_date", "notice_days", "auto_renew", "contract_type", "annual_value",
}

REQUIRED_MONTHLY_FIELDS = {
    "contract_id", "vendor", "product", "month_label", "year", "month",
    "budget_forecast", "actual_spend", "variance", "variance_pct",
    "seats_active", "utilization_rate",
}


def validate_workbook(path: str) -> list[str]:
    try:
        import openpyxl
    except ImportError:
        return ["openpyxl not installed — run: pip install openpyxl>=3.1"]

    errors = []
    try:
        wb = openpyxl.load_workbook(path)
    except Exception as e:
        return [f"Cannot open workbook: {e}"]

    for sheet in REQUIRED_SHEETS:
        if sheet not in wb.sheetnames:
            errors.append(f"Missing sheet: {sheet}")

    if "Contracts" in wb.sheetnames:
        ws = wb["Contracts"]
        headers = {c.value for c in next(ws.iter_rows(min_row=1, max_row=1))}
        missing = REQUIRED_CONTRACT_FIELDS - headers
        if missing:
            errors.append(f"Contracts sheet missing columns: {missing}")
        row_count = ws.max_row - 1
        if row_count < 10:
            errors.append(f"Contracts sheet has only {row_count} data rows (expected ≥10)")

    if "Monthly_Spend" in wb.sheetnames:
        ws = wb["Monthly_Spend"]
        headers = {c.value for c in next(ws.iter_rows(min_row=1, max_row=1))}
        missing = REQUIRED_MONTHLY_FIELDS - headers
        if missing:
            errors.append(f"Monthly_Spend sheet missing columns: {missing}")
        row_count = ws.max_row - 1
        if row_count < 100:
            errors.append(f"Monthly_Spend has only {row_count} rows (expected ≥100)")

    return errors


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/software_contracts.xlsx"
    errs = validate_workbook(path)
    if errs:
        print(f"Schema validation FAILED ({len(errs)} errors):")
        for e in errs:
            print(f"  ✗ {e}")
        sys.exit(1)
    else:
        print(f"Schema validation PASSED — {path}")

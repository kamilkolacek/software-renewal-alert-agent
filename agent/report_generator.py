"""Generates all Excel outputs in the outputs/ directory."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from data_loader import DataLoader, parse_flag
from renewal_checker import RenewalChecker
from spend_analyzer import SpendAnalyzer
from utilization_tracker import UtilizationTracker
from alerter import Alerter
from forecaster import Forecaster

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")


def _wb():
    import openpyxl
    return openpyxl.Workbook()


def _header(ws, headers: list, color: str = "1E3A5F"):
    from openpyxl.styles import Font, PatternFill, Alignment
    fill = PatternFill("solid", fgColor=color)
    font = Font(bold=True, color="FFFFFF", size=11)
    ws.append(headers)
    for cell in ws[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center")


def _auto_width(ws, min_w: int = 10, max_w: int = 45):
    for col in ws.columns:
        cl = col[0].column_letter
        w = max((len(str(c.value or "")) for c in col), default=min_w)
        ws.column_dimensions[cl].width = min(max(w + 2, min_w), max_w)


def _severity_color(severity: str) -> str:
    return {"CRITICAL": "FF4757", "HIGH": "F59E0B", "MEDIUM": "A855F7", "LOW": "00D4FF"}.get(
        severity, "888888"
    )


# ── 1. Alerts Report ─────────────────────────────────────────────────────────

def write_alerts_report(contracts: list, path: str):
    from openpyxl.styles import Font, PatternFill, Alignment

    alerter = Alerter(contracts)
    summary = alerter.summary()
    alerts = summary["alerts"]

    wb = _wb()
    ws = wb.active
    ws.title = "Alerts"

    # Summary row
    ws.append(["Alert Summary", "", "", "", "", ""])
    ws.append(["Total", summary["total"], "CRITICAL", summary["critical"],
               "HIGH", summary["high"]])
    ws.append(["MEDIUM", summary["medium"], "LOW", summary["low"], "", ""])
    ws.append([])

    headers = ["alert_id", "severity", "alert_type", "vendor", "product",
               "message", "days_to_renewal", "annual_value", "variance_pct",
               "utilization_rate", "auto_renew_risk", "department", "owner"]
    _header(ws, headers)

    for a in alerts:
        row = [
            a.alert_id, a.severity, a.alert_type, a.vendor, a.product,
            a.message,
            a.days_to_renewal if a.days_to_renewal is not None else "",
            round(a.annual_value, 2),
            f"{a.variance_pct * 100:.1f}%" if a.variance_pct is not None else "",
            f"{a.utilization_rate * 100:.0f}%" if a.utilization_rate is not None else "",
            "Yes" if a.auto_renew_risk else "No",
            a.department, a.owner,
        ]
        ws.append(row)
        # Color severity cell
        sev_cell = ws.cell(row=ws.max_row, column=2)
        sev_cell.fill = PatternFill("solid", fgColor=_severity_color(a.severity))
        sev_cell.font = Font(bold=True, color="FFFFFF")

    _auto_width(ws)
    ws.freeze_panes = "A5"

    wb.save(path)
    print(f"  ✓ alerts_report.xlsx  ({len(alerts)} alerts)")


# ── 2. Renewal Calendar ───────────────────────────────────────────────────────

def write_renewal_calendar(contracts: list, path: str):
    from openpyxl.styles import Font, PatternFill
    from datetime import date

    checker = RenewalChecker()
    enriched = [checker.enrich(c) for c in contracts]
    enriched_sorted = sorted(
        enriched,
        key=lambda c: (c.get("days_to_renewal") or 9999)
    )

    wb = _wb()
    ws = wb.active
    ws.title = "Renewal Calendar"

    headers = [
        "contract_id", "vendor", "product", "category", "renewal_date",
        "days_to_renewal", "severity", "auto_renew", "notice_days",
        "annual_value", "department", "owner", "contract_type",
    ]
    _header(ws, headers, color="0D3B6E")

    for c in enriched_sorted:
        severity = c.get("renewal_severity", "")
        row = [
            c["contract_id"], c["vendor"], c["product"], c["category"],
            c["renewal_date"].isoformat() if hasattr(c.get("renewal_date"), "isoformat") else str(c.get("renewal_date", "")),
            c.get("days_to_renewal", ""),
            severity,
            "Yes" if parse_flag(c.get("auto_renew")) else "No",
            c.get("notice_days", ""),
            round(c.get("annual_value", 0), 2),
            c.get("department", ""),
            c.get("owner", ""),
            c.get("contract_type", ""),
        ]
        ws.append(row)
        if severity:
            color = _severity_color(severity)
            for col in range(1, len(headers) + 1):
                cell = ws.cell(row=ws.max_row, column=col)
                cell.fill = PatternFill("solid", fgColor=color + "33")

    _auto_width(ws)
    ws.freeze_panes = "A2"
    wb.save(path)
    print(f"  ✓ renewal_calendar.xlsx  ({len(enriched_sorted)} contracts)")


# ── 3. Vendor Spend Report ────────────────────────────────────────────────────

def write_vendor_spend_report(contracts: list, path: str):
    from openpyxl.styles import Font, PatternFill, Alignment
    from collections import defaultdict

    wb = _wb()

    # Sheet 1: All-vendor monthly summary
    ws_all = wb.active
    ws_all.title = "All Vendors"

    all_months = sorted({
        row["month_label"]
        for c in contracts for row in c.get("monthly", [])
    })

    # Build header: vendor | product | category | [month1_forecast, month1_actual] * N
    header = ["vendor", "product", "category", "annual_value"]
    for m in all_months:
        header.append(f"{m}_forecast")
        header.append(f"{m}_actual")
    _header(ws_all, header, color="1A3A5C")

    for c in contracts:
        monthly_map = {r["month_label"]: r for r in c.get("monthly", [])}
        row = [c["vendor"], c["product"], c["category"], c.get("annual_value", 0)]
        for m in all_months:
            r = monthly_map.get(m, {})
            row.append(round(r.get("budget_forecast", 0), 2))
            row.append(round(r.get("actual_spend", 0), 2))
        ws_all.append(row)

    _auto_width(ws_all)
    ws_all.freeze_panes = "E2"

    # Sheet 2: Monthly totals summary (sum across all vendors)
    ws_tot = wb.create_sheet("Monthly Totals")
    _header(ws_tot, ["month", "total_forecast", "total_actual", "variance", "variance_pct"],
            color="1A3A5C")
    for m in all_months:
        fc = sum(r["budget_forecast"] for c in contracts
                 for r in c.get("monthly", []) if r["month_label"] == m)
        ac = sum(r["actual_spend"] for c in contracts
                 for r in c.get("monthly", []) if r["month_label"] == m)
        var = round(ac - fc, 2)
        vpct = round((ac - fc) / fc * 100, 2) if fc else 0
        ws_tot.append([m, round(fc, 2), round(ac, 2), var, vpct])
    _auto_width(ws_tot)

    # Sheet 3: Category breakdown
    ws_cat = wb.create_sheet("By Category")
    _header(ws_cat, ["category", "vendors", "total_annual_spend", "avg_utilization_pct"],
            color="1A3A5C")
    cat_data: dict = defaultdict(lambda: {"count": 0, "spend": 0, "util": [], })
    for c in contracts:
        cat = c.get("category", "Other")
        cat_data[cat]["count"] += 1
        cat_data[cat]["spend"] += c.get("annual_value", 0)
        if c.get("monthly"):
            rates = [r["utilization_rate"] for r in c["monthly"]]
            cat_data[cat]["util"].extend(rates)
    for cat, d in sorted(cat_data.items()):
        avg_util = round(sum(d["util"]) / len(d["util"]) * 100, 1) if d["util"] else 0
        ws_cat.append([cat, d["count"], round(d["spend"], 2), avg_util])
    _auto_width(ws_cat)

    wb.save(path)
    print(f"  ✓ vendor_spend_report.xlsx  ({len(contracts)} vendors, {len(all_months)} months)")


# ── 4. Utilization Report ─────────────────────────────────────────────────────

def write_utilization_report(contracts: list, path: str):
    from openpyxl.styles import Font, PatternFill

    tracker = UtilizationTracker()
    enriched = [tracker.enrich(c) for c in contracts]
    enriched_sorted = sorted(
        enriched,
        key=lambda c: (c.get("current_utilization_rate") or 1.0)
    )

    wb = _wb()
    ws = wb.active
    ws.title = "Utilization"

    headers = [
        "contract_id", "vendor", "product", "category",
        "seats_purchased", "seats_active_latest",
        "utilization_rate_pct", "severity",
        "wasted_seats", "monthly_waste", "annual_waste",
        "department", "owner",
    ]
    _header(ws, headers, color="1A3A5C")

    total_waste = 0.0
    for c in enriched_sorted:
        rate = c.get("current_utilization_rate")
        latest_monthly = c.get("monthly", [{}])[-1] if c.get("monthly") else {}
        severity = c.get("utilization_severity", "")
        annual_waste = c.get("annual_waste_cost", 0) or 0
        total_waste += annual_waste

        row = [
            c["contract_id"], c["vendor"], c["product"], c["category"],
            c.get("seats_purchased", 1),
            latest_monthly.get("seats_active", ""),
            f"{(rate or 0) * 100:.0f}%" if rate is not None else "N/A",
            severity,
            c.get("wasted_seats", 0),
            round(c.get("monthly_waste_cost", 0), 2),
            round(annual_waste, 2),
            c.get("department", ""),
            c.get("owner", ""),
        ]
        ws.append(row)
        if severity:
            for col in range(1, len(headers) + 1):
                ws.cell(row=ws.max_row, column=col).fill = PatternFill(
                    "solid", fgColor=_severity_color(severity) + "33"
                )

    ws.append([])
    ws.append(["", "", "", "", "", "", "", "TOTAL ANNUAL WASTE", "", "", round(total_waste, 2), "", ""])

    _auto_width(ws)
    ws.freeze_panes = "A2"
    wb.save(path)
    print(f"  ✓ utilization_report.xlsx  (total waste: ${total_waste:,.0f}/yr)")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "software_contracts.xlsx")
    out_dir = os.path.join(os.path.dirname(__file__), "..", "outputs")
    os.makedirs(out_dir, exist_ok=True)

    print("Loading data...")
    loader = DataLoader(data_path)
    contracts = loader.load()
    print(f"  {len(contracts)} contracts loaded")

    # Enrich with renewal + spend + utilization
    checker = RenewalChecker()
    analyzer = SpendAnalyzer()
    tracker = UtilizationTracker()
    for c in contracts:
        checker.enrich(c)
        analyzer.enrich(c)
        tracker.enrich(c)

    print("\nGenerating reports...")
    write_alerts_report(contracts, os.path.join(out_dir, "alerts_report.xlsx"))
    write_renewal_calendar(contracts, os.path.join(out_dir, "renewal_calendar.xlsx"))
    write_vendor_spend_report(contracts, os.path.join(out_dir, "vendor_spend_report.xlsx"))
    write_utilization_report(contracts, os.path.join(out_dir, "utilization_report.xlsx"))
    print("\nAll reports written to outputs/")

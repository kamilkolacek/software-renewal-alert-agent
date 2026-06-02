"""
Synthetic software contract data generator.
Produces software_contracts.xlsx with 2,016 rows of monthly spend data.
seed=42 — fully reproducible.
"""
import random
import sys
import os
from datetime import date, timedelta
from dataclasses import dataclass
from typing import List, Tuple, Optional

random.seed(42)

TODAY = date(2026, 6, 1)
DATA_START = date(2024, 6, 1)
MONTHS_OF_DATA = 24

# (vendor, product, category, department, seats_type, seats, seat_cost_monthly, base_annual)
#   seats_type: "per_seat" or "flat"
#   For "flat", seat_cost_monthly is irrelevant (annual_value = base_annual)
VENDORS: List[Tuple] = [
    # CRM
    ("Salesforce",       "Sales Cloud",            "CRM",                    "Sales",         "per_seat",  45,  95,  51300),
    ("Salesforce",       "Service Cloud",           "Customer Support",       "Support",       "per_seat",  20,  80,  19200),
    ("Salesforce",       "Marketing Cloud",         "Marketing Automation",   "Marketing",     "flat",       1,   0,  48000),
    ("HubSpot",          "Sales Hub Pro",           "CRM",                    "Sales",         "per_seat",  18,  90,  19440),
    ("HubSpot",          "Marketing Hub Pro",       "Marketing Automation",   "Marketing",     "flat",       1,   0,  10800),
    ("HubSpot",          "Service Hub",             "Customer Support",       "Support",       "per_seat",  10,  50,   6000),
    ("Pipedrive",        "Sales CRM Advanced",      "CRM",                    "Sales",         "per_seat",  12,  50,   7200),
    ("Zoho CRM",         "Enterprise",              "CRM",                    "Sales",         "per_seat",  8,   40,   3840),

    # Monitoring & DevOps
    ("Datadog",          "Infrastructure",          "Monitoring",             "Engineering",   "flat",       1,   0, 102000),
    ("Datadog",          "APM",                     "Application Performance","Engineering",   "flat",       1,   0,  38400),
    ("Datadog",          "Log Management",          "Logging",                "Engineering",   "flat",       1,   0,  18000),
    ("PagerDuty",        "Business",                "Incident Management",    "Engineering",   "per_seat",  25,  21,   6300),
    ("New Relic",        "Full Platform",           "Observability",          "Engineering",   "flat",       1,   0,  21600),
    ("Splunk",           "Cloud",                   "SIEM / Logging",         "Security",      "flat",       1,   0, 144000),
    ("Grafana",          "Cloud Pro",               "Visualization",          "Engineering",   "flat",       1,   0,   4800),
    ("Sentry",           "Team",                    "Error Tracking",         "Engineering",   "flat",       1,   0,   1680),
    ("OpsGenie",         "Standard",                "Alerting",               "Engineering",   "per_seat",  20,  19,   4560),

    # Collaboration
    ("Slack",            "Business+",               "Communication",          "All",           "per_seat",  72, 15,  12960),
    ("Zoom",             "Business",                "Video Conferencing",     "All",           "per_seat",  72, 20,  17280),
    ("Microsoft 365",    "Business Premium",        "Productivity Suite",     "All",           "per_seat",  72, 22,  19008),
    ("Google Workspace", "Business Plus",           "Productivity Suite",     "All",           "per_seat",  72, 18,  15552),
    ("Loom",             "Business",                "Video Messaging",        "All",           "per_seat",  35, 12.5, 5250),
    ("Miro",             "Business",                "Visual Collaboration",   "Product",       "per_seat",  30, 16,   5760),
    ("Calendly",         "Teams",                   "Scheduling",             "All",           "per_seat",  25,  8,   2400),

    # Project Management
    ("Jira",             "Software Standard",       "Project Management",     "Engineering",   "per_seat",  60, 8.15, 5868),
    ("Confluence",       "Standard",                "Documentation",          "Engineering",   "per_seat",  60,  5.75, 4140),
    ("Asana",            "Business",                "Project Management",     "Product",       "per_seat",  30, 24.99, 8996),
    ("Monday.com",       "Pro",                     "Work Management",        "Operations",    "per_seat",  25, 16,   4800),
    ("Linear",           "Business",                "Issue Tracking",         "Engineering",   "per_seat",  35,  8,   3360),
    ("Notion",           "Team",                    "Knowledge Management",   "All",           "per_seat",  60,  8,   5760),
    ("Airtable",         "Business",                "Database / No-Code",     "Operations",    "per_seat",  20, 20,   4800),

    # Cloud Infrastructure
    ("AWS",              "Cloud Services",          "Cloud Infrastructure",   "Engineering",   "flat",       1,   0, 222000),
    ("GCP",              "Cloud Services",          "Cloud Infrastructure",   "Engineering",   "flat",       1,   0,  76800),
    ("Azure",            "Cloud Services",          "Cloud Infrastructure",   "Engineering",   "flat",       1,   0,  50400),
    ("Cloudflare",       "Business",                "CDN / Security",         "Engineering",   "flat",       1,   0,   9600),
    ("Fastly",           "Enterprise CDN",          "CDN",                    "Engineering",   "flat",       1,   0,  28800),
    ("Heroku",           "Standard",                "App Hosting",            "Engineering",   "flat",       1,   0,  14400),
    ("Vercel",           "Pro",                     "Frontend Deployment",    "Engineering",   "per_seat",  12, 20,   2880),

    # Security
    ("Okta",             "Workforce Identity",      "Identity Management",    "IT",            "per_seat",  80, 15,  14400),
    ("1Password",        "Teams",                   "Password Management",    "IT",            "per_seat",  72,  7.99,  6904),
    ("CrowdStrike",      "Falcon Pro",              "Endpoint Security",      "Security",      "per_seat",  72, 15,  12960),
    ("Snyk",             "Team",                    "Code Security",          "Engineering",   "per_seat",  25, 25,   7500),
    ("Qualys",           "VMDR",                    "Vulnerability Mgmt",     "Security",      "flat",       1,   0,  43200),
    ("Duo Security",     "Business",                "Multi-Factor Auth",      "IT",            "per_seat",  80,  6,   5760),
    ("Wiz",              "Enterprise",              "Cloud Security",         "Security",      "flat",       1,   0,  48000),

    # Data & Analytics
    ("Snowflake",        "Enterprise",              "Data Warehouse",         "Data",          "flat",       1,   0, 168000),
    ("Looker",           "Standard",                "Business Intelligence",  "Data",          "per_seat",  20,  50,  12000),
    ("Tableau",          "Creator",                 "Data Visualization",     "Data",          "per_seat",  10,  70,   8400),
    ("Amplitude",        "Growth",                  "Product Analytics",      "Product",       "flat",       1,   0,  28800),
    ("Mixpanel",         "Growth",                  "Product Analytics",      "Product",       "flat",       1,   0,  19200),
    ("dbt Cloud",        "Team",                    "Data Transformation",    "Data",          "per_seat",   8,  50,   4800),
    ("Segment",          "Team",                    "Customer Data Platform", "Data",          "flat",       1,   0,  28800),

    # HR & Finance
    ("Workday",          "HCM",                     "HR Management",          "HR",            "flat",       1,   0, 216000),
    ("BambooHR",         "Advantage",               "HR Management",          "HR",            "per_seat",  70,  8.25, 6930),
    ("Rippling",         "Core",                    "HR / Payroll",           "HR",            "per_seat",  68,  8,   6528),
    ("Gusto",            "Plus",                    "Payroll",                "Finance",       "per_seat",  68,  12,   9792),
    ("Expensify",        "Collect",                 "Expense Management",     "Finance",       "per_seat",  50,  10,   6000),
    ("QuickBooks Online","Advanced",                "Accounting",             "Finance",       "per_seat",   5,  90,   5400),
    ("SAP",              "S/4HANA Cloud",           "ERP",                    "Finance",       "flat",       1,   0, 288000),

    # Marketing & Sales Tools
    ("Marketo",          "Select",                  "Marketing Automation",   "Marketing",     "flat",       1,   0,  67200),
    ("Mailchimp",        "Standard",                "Email Marketing",        "Marketing",     "flat",       1,   0,   5760),
    ("SendGrid",         "Pro",                     "Email Infrastructure",   "Engineering",   "flat",       1,   0,   9600),
    ("Twilio",           "Pay-as-you-go",           "Communications API",     "Engineering",   "flat",       1,   0,  14400),
    ("Intercom",         "Support",                 "Customer Messaging",     "Support",       "flat",       1,   0,  33600),
    ("Drift",            "Advanced",                "Conversational Marketing","Marketing",    "flat",       1,   0,  28800),
    ("Gong",             "Platform",                "Revenue Intelligence",   "Sales",         "per_seat",  22,  90,  23760),
    ("Outreach",         "Standard",                "Sales Engagement",       "Sales",         "per_seat",  18,  100, 21600),
    ("SalesLoft",        "Advanced",                "Sales Engagement",       "Sales",         "per_seat",  15,  100, 18000),

    # Engineering Tools
    ("GitHub",           "Enterprise",              "Code Repository",        "Engineering",   "per_seat",  55,  21,  13860),
    ("GitLab",           "Premium",                 "DevOps Platform",        "Engineering",   "per_seat",  25,  29,   8700),
    ("CircleCI",         "Performance",             "CI / CD",                "Engineering",   "flat",       1,   0,  21600),
    ("LaunchDarkly",     "Starter",                 "Feature Flags",          "Engineering",   "flat",       1,   0,  14400),

    # Legal & Contracts
    ("DocuSign",         "Business Pro",            "eSignature",             "Legal",         "per_seat",  12,  45,   6480),
    ("Ironclad",         "Essentials",              "Contract Management",    "Legal",         "flat",       1,   0,  28800),

    # Design
    ("Figma",            "Organization",            "Design Platform",        "Design",        "per_seat",  15,  75,  13500),
    ("Adobe Creative",   "Teams",                   "Creative Suite",         "Design",        "per_seat",   6,  80,   5760),

    # Customer Success
    ("Zendesk",          "Suite Growth",            "Customer Support",       "Support",       "per_seat",  15,  89,  16020),
    ("Freshdesk",        "Growth",                  "Customer Support",       "Support",       "per_seat",   8,  35,   3360),
    ("Gainsight",        "NXT",                     "Customer Success",       "Support",       "flat",       1,   0,  57600),
    ("ChurnZero",        "Standard",                "Customer Success",       "Support",       "flat",       1,   0,  43200),

    # Misc
    ("Stripe",           "Standard",                "Payment Processing",     "Finance",       "flat",       1,   0,   7200),
    ("Twilio Segment",   "Business",                "CDP",                    "Data",          "flat",       1,   0,  14400),
    ("Retool",           "Team",                    "Internal Tools",         "Engineering",   "per_seat",   8,  50,   4800),
    ("Dovetail",         "Team",                    "User Research",          "Product",       "per_seat",   6,  40,   2880),
]

OWNERS = ["alice@flowsync.io", "bob@flowsync.io", "carol@flowsync.io",
          "david@flowsync.io", "eve@flowsync.io", "frank@flowsync.io"]

CONTRACT_TYPES = ["annual", "annual", "annual", "multi-year", "monthly"]

# Renewal dates spread across next 3 months for realistic alert data
RENEWAL_SCENARIOS = [
    # (days_from_today, auto_renew, notice_days)
    (3,   True,  30),   # CRITICAL + auto-renew risk
    (5,   False, 30),   # CRITICAL
    (7,   True,  14),   # CRITICAL
    (12,  True,  30),   # HIGH + auto-renew risk
    (18,  False, 30),   # HIGH
    (25,  True,  30),   # HIGH
    (29,  False, 14),   # HIGH
    (35,  True,  30),   # MEDIUM
    (42,  False, 30),   # MEDIUM
    (55,  True,  14),   # MEDIUM
    (58,  False, 30),   # MEDIUM
    (65,  False, 30),   # LOW
    (72,  True,  30),   # LOW
    (80,  False, 30),   # LOW
    (85,  False, 14),   # LOW
]


@dataclass
class ContractRecord:
    contract_id: str
    vendor: str
    product: str
    category: str
    department: str
    owner: str
    seats_purchased: int
    seat_cost_monthly: float
    contract_start: date
    contract_end: date
    renewal_date: date
    notice_days: int
    auto_renew: bool
    contract_type: str
    annual_value: float


def _month_add(d: date, months: int) -> date:
    m = d.month - 1 + months
    year = d.year + m // 12
    month = m % 12 + 1
    return d.replace(year=year, month=month, day=1)


def _months_between(start: date, end: date) -> int:
    return (end.year - start.year) * 12 + (end.month - start.month)


def _variance_profile():
    """Return (over_bias, volatility) — how a contract behaves vs budget."""
    profiles = [
        (0.00, 0.03),   # tight/on-budget
        (0.05, 0.04),   # slight over-spend
        (0.12, 0.05),   # moderate over-spend → MEDIUM alerts
        (0.22, 0.06),   # significant over-spend → HIGH
        (0.35, 0.07),   # heavy over-spend → CRITICAL
        (-0.05, 0.03),  # slight under-spend
        (-0.10, 0.04),  # notable under-spend (unused)
        (0.08, 0.08),   # volatile / unpredictable
    ]
    weights = [35, 20, 15, 5, 3, 10, 7, 5]
    return random.choices(profiles, weights=weights)[0]


def _utilization_profile(seats_purchased: int):
    """Return (base_util, drift) — utilization trajectory."""
    if seats_purchased <= 1:
        return (1.0, 0.0)
    profiles = [
        (0.92, 0.01),   # near-full
        (0.80, 0.02),   # healthy
        (0.70, 0.03),   # ok
        (0.55, 0.04),   # underutilized → LOW/MEDIUM
        (0.40, 0.05),   # poor → HIGH
        (0.25, 0.05),   # very poor → CRITICAL
    ]
    weights = [20, 30, 25, 12, 8, 5]
    return random.choices(profiles, weights=weights)[0]


def generate_contracts() -> List[ContractRecord]:
    contracts = []
    renewal_idx = 0

    for i, row in enumerate(VENDORS):
        vendor, product, category, dept, seats_type, seats, seat_cost, annual = row
        cid = f"C{i+1:03d}"

        # Assign renewal scenario for first 15 vendors, rest get longer horizons
        if renewal_idx < len(RENEWAL_SCENARIOS):
            days_out, auto, notice = RENEWAL_SCENARIOS[renewal_idx]
            renewal_idx += 1
        else:
            days_out = random.randint(91, 540)
            auto = random.random() < 0.6
            notice = random.choice([14, 30, 60, 90])

        renewal_date = TODAY + timedelta(days=days_out)
        contract_type = random.choice(CONTRACT_TYPES)

        # contract_end = renewal_date, start = 1 or 2 years before
        years_back = 2 if contract_type == "multi-year" else 1
        contract_start = _month_add(renewal_date, -(years_back * 12))
        contract_end = renewal_date

        contracts.append(ContractRecord(
            contract_id=cid,
            vendor=vendor,
            product=product,
            category=category,
            department=dept,
            owner=random.choice(OWNERS),
            seats_purchased=seats,
            seat_cost_monthly=float(seat_cost),
            contract_start=contract_start,
            contract_end=contract_end,
            renewal_date=renewal_date,
            notice_days=notice,
            auto_renew=auto,
            contract_type=contract_type,
            annual_value=float(annual),
        ))

    return contracts


def generate_monthly_rows(contracts: List[ContractRecord]) -> List[dict]:
    rows = []
    for c in contracts:
        monthly_base = c.annual_value / 12
        over_bias, volatility = _variance_profile()
        util_base, util_drift = _utilization_profile(c.seats_purchased)

        for m in range(MONTHS_OF_DATA):
            month_date = _month_add(DATA_START, m)
            month_label = month_date.strftime("%Y-%m")

            # Budget grows slightly each quarter
            qtr_growth = 1 + (m // 3) * 0.008
            forecast = round(monthly_base * qtr_growth, 2)

            # Actual has bias + random noise
            noise = random.gauss(0, volatility)
            actual = round(forecast * (1 + over_bias + noise), 2)
            actual = max(0.0, actual)

            variance = round(actual - forecast, 2)
            variance_pct = round((actual - forecast) / forecast, 4) if forecast else 0.0

            # Utilization drifts over time
            if c.seats_purchased > 1:
                drift = util_drift * random.gauss(0, 1) * (m / MONTHS_OF_DATA)
                util_rate = max(0.05, min(1.0, util_base + drift))
                seats_active = max(1, round(c.seats_purchased * util_rate))
            else:
                util_rate = 1.0
                seats_active = 1

            rows.append({
                "contract_id": c.contract_id,
                "vendor": c.vendor,
                "product": c.product,
                "month_label": month_label,
                "year": month_date.year,
                "month": month_date.month,
                "budget_forecast": forecast,
                "actual_spend": actual,
                "variance": variance,
                "variance_pct": variance_pct,
                "seats_active": seats_active,
                "utilization_rate": round(util_rate, 4),
            })

    return rows


def write_excel(contracts: List[ContractRecord], monthly: List[dict], path: str):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # ── Contracts sheet ──────────────────────────────────────────────────────
    ws_c = wb.create_sheet("Contracts")
    contract_headers = [
        "contract_id", "vendor", "product", "category", "department", "owner",
        "seats_purchased", "seat_cost_monthly", "contract_start", "contract_end",
        "renewal_date", "notice_days", "auto_renew", "contract_type", "annual_value",
    ]
    _write_header_row(ws_c, contract_headers)
    for c in contracts:
        ws_c.append([
            c.contract_id, c.vendor, c.product, c.category, c.department, c.owner,
            c.seats_purchased, c.seat_cost_monthly,
            c.contract_start.isoformat(), c.contract_end.isoformat(),
            c.renewal_date.isoformat(), c.notice_days,
            "Yes" if c.auto_renew else "No",
            c.contract_type, c.annual_value,
        ])
    _auto_width(ws_c)

    # ── Monthly_Spend sheet ──────────────────────────────────────────────────
    ws_m = wb.create_sheet("Monthly_Spend")
    monthly_headers = [
        "contract_id", "vendor", "product", "month_label", "year", "month",
        "budget_forecast", "actual_spend", "variance", "variance_pct",
        "seats_active", "utilization_rate",
    ]
    _write_header_row(ws_m, monthly_headers)
    for row in monthly:
        ws_m.append([row[h] for h in monthly_headers])
    _auto_width(ws_m)

    # ── Vendor_Summary sheet ─────────────────────────────────────────────────
    ws_v = wb.create_sheet("Vendor_Summary")
    summary_headers = [
        "vendor", "product", "category", "annual_value",
        "avg_monthly_forecast", "avg_monthly_actual", "avg_variance_pct",
        "seats_purchased", "avg_utilization_rate",
    ]
    _write_header_row(ws_v, summary_headers)

    from collections import defaultdict
    vendor_monthly: dict = defaultdict(list)
    for row in monthly:
        vendor_monthly[row["contract_id"]].append(row)

    for c in contracts:
        rows = vendor_monthly[c.contract_id]
        if not rows:
            continue
        avg_fc = sum(r["budget_forecast"] for r in rows) / len(rows)
        avg_ac = sum(r["actual_spend"] for r in rows) / len(rows)
        avg_vp = sum(r["variance_pct"] for r in rows) / len(rows)
        avg_ut = sum(r["utilization_rate"] for r in rows) / len(rows)
        ws_v.append([
            c.vendor, c.product, c.category, c.annual_value,
            round(avg_fc, 2), round(avg_ac, 2), round(avg_vp, 4),
            c.seats_purchased, round(avg_ut, 4),
        ])
    _auto_width(ws_v)

    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    wb.save(path)
    print(f"Saved {path}  ({len(contracts)} contracts, {len(monthly)} monthly rows)")


def _write_header_row(ws, headers: list):
    from openpyxl.styles import Font, PatternFill, Alignment
    fill = PatternFill("solid", fgColor="1E3A5F")
    font = Font(bold=True, color="FFFFFF", size=11)
    ws.append(headers)
    for cell in ws[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center")


def _auto_width(ws, min_width: int = 10, max_width: int = 40):
    for col in ws.columns:
        col_letter = col[0].column_letter
        max_len = max((len(str(cell.value or "")) for cell in col), default=min_width)
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, min_width), max_width)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "data/software_contracts.xlsx"
    print("Generating synthetic contract data (seed=42)...")
    contracts = generate_contracts()
    monthly = generate_monthly_rows(contracts)
    print(f"  {len(contracts)} contracts × {MONTHS_OF_DATA} months = {len(monthly)} rows")
    write_excel(contracts, monthly, out)
    print("Done.")

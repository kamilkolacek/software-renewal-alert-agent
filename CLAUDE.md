# CLAUDE.md — Software Renewal Alert Agent

## Project Overview

A SaaS contract management agent for startups/SMBs. Monitors renewal dates, spend variance, and license utilization. Fires prioritized alerts and generates Excel/HTML reports. All data is synthetic (seed=42).

## Key Architecture Decisions

- **No external API calls** — all data loaded from local Excel/JSON files
- **openpyxl only** — single dependency for Excel I/O; no pandas
- **Self-contained dashboard** — all chart data embedded inline in HTML
- **Seed-reproducible data** — `random.seed(42)` throughout; re-running generator produces identical output

## Running the Agent

```bash
make data        # Regenerate software_contracts.xlsx
make outputs     # Generate all Excel reports in outputs/
make test        # Run all 42 tests
make dashboard   # Open dashboard in browser
make all         # Full pipeline: data → validate → outputs → test
```

## Module Responsibilities

| Module | What It Owns |
|---|---|
| `data_loader.py` | Reads software_contracts.xlsx → list of contract dicts |
| `renewal_checker.py` | Computes days_to_renewal; buckets into 7/30/60/90 day windows |
| `spend_analyzer.py` | Computes monthly variance, YTD delta, trend direction |
| `utilization_tracker.py` | Computes utilization_rate per contract; flags waste |
| `alerter.py` | Aggregates all checkers → sorted FiredAlert list |
| `reporter.py` | Returns plain-English narrative strings |
| `forecaster.py` | Linear regression on trailing 6 months → 3/6-month forecast |
| `report_generator.py` | Writes outputs/*.xlsx using openpyxl |

## Data Model

**Contract fields:**
`contract_id, vendor, product, category, department, owner, seats_purchased, seat_cost_monthly, contract_start, contract_end, renewal_date, notice_days, auto_renew, contract_type`

**Monthly snapshot fields:**
`contract_id, vendor, product, month_label, budget_forecast, actual_spend, variance, variance_pct, seats_active, utilization_rate`

**Alert fields:**
`alert_id, contract_id, vendor, severity, alert_type, message, days_to_renewal, annual_value, variance_pct, utilization_rate`

## Alert Severity Rules

- CRITICAL: renewal ≤7 days | spend variance >30% | utilization <30%
- HIGH: renewal 8–30 days | spend variance 20–30% | utilization 30–50%
- MEDIUM: renewal 31–60 days | spend variance 10–20% | utilization 50–70%
- LOW: renewal 61–90 days | spend variance 5–10% | utilization 70–80%

## Design System (Dashboard)

- Background: `#0D1117`
- Card: `#161B22`
- Border: `#30363D`
- Cyan (primary): `#00D4FF`
- Purple (secondary): `#A855F7`
- Green (on-track): `#00FF94`
- Amber (warning): `#F59E0B`
- Red (critical): `#FF4757`
- Chart library: Chart.js 4.4 via CDN

## Test Philosophy

- Run tests from repo root: `python3 agent/tests/test_*.py`
- No mocking — all tests use the real synthetic data file
- Each test file has its own `if __name__ == '__main__'` runner with pass/fail count

## Common Pitfalls

- Always import agent modules with `sys.path.insert(0, 'agent')` from repo root
- `renewal_date` is a `datetime.date` object; compare with `date.today()`
- All monetary values are monthly USD (not annual)
- `variance_pct` can be negative (under-spend) — alerts only fire for over-spend

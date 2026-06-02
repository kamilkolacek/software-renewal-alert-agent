# Skill: Reporting

**Modules:** `agent/reporter.py`, `agent/report_generator.py`  
**Type:** Narrative and Excel output generation

## What This Skill Does

Two complementary reporting capabilities:

1. **`reporter.py`** — Generates plain-English narrative sentences for alerts and portfolio summaries. Template-based, no LLM required.

2. **`report_generator.py`** — Writes formatted Excel reports to the `outputs/` directory with color-coded severity highlighting.

---

## reporter.py — Narrative Functions

| Function | Output |
|---|---|
| `renewal_narrative(contract, days)` | One-paragraph renewal urgency description |
| `spend_narrative(contract, variance_pct)` | Budget variance status with trend context |
| `utilization_narrative(contract)` | License efficiency analysis with waste quantification |
| `monthly_summary(contracts, ref_date)` | Portfolio-wide KPI summary dict with narrative string |

## Usage Example

```python
from reporter import renewal_narrative, monthly_summary
from renewal_checker import RenewalChecker

checker = RenewalChecker()
enriched = [checker.enrich(c) for c in contracts]
summary = monthly_summary(enriched)
print(summary['narrative'])
```

---

## report_generator.py — Excel Outputs

| Report | Contents | Path |
|---|---|---|
| Alerts Report | All fired alerts with severity color bands | `outputs/alerts_report.xlsx` |
| Renewal Calendar | All 84 contracts sorted by renewal urgency | `outputs/renewal_calendar.xlsx` |
| Vendor Spend Report | Monthly actuals vs forecast (all vendors + totals) | `outputs/vendor_spend_report.xlsx` |
| Utilization Report | Per-contract utilization rates + waste costs | `outputs/utilization_report.xlsx` |

## Regenerate All Reports

```bash
make outputs
# or:
python3 agent/report_generator.py
```

---

## Key Considerations

- Narrative functions are pure (no side effects) — safe to call in any context
- Excel reports overwrite any existing file at the output path
- Severity color coding uses openpyxl `PatternFill` — requires openpyxl ≥ 3.1
- The `vendor_spend_report.xlsx` has 3 sheets: All Vendors, Monthly Totals, By Category

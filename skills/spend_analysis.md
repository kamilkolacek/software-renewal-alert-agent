# Skill: Spend Analysis

**Module:** `agent/spend_analyzer.py`  
**Type:** Budget variance analysis

## What This Skill Does

Computes monthly spend variance (actuals vs. forecast) for each contract, identifies over-budget situations, calculates YTD cumulative variance, and detects spend trend direction (up/down/flat).

## Inputs

- Contract records with `monthly` list containing `budget_forecast`, `actual_spend`
- Configurable `trailing_months` window (default: 6)

## Outputs

- `latest_variance_pct` — float, positive = over-spend
- `variance_severity` — CRITICAL / HIGH / MEDIUM / LOW / None
- `ytd_variance` — cumulative over/under-spend across all months
- `trailing_avg_actual` — average actual spend in trailing window
- `spend_trend` — "up" / "down" / "flat"

## Alert Thresholds

| Severity | Monthly Variance |
|---|---|
| CRITICAL | > 30% over budget |
| HIGH | 20–30% over budget |
| MEDIUM | 10–20% over budget |
| LOW | 5–10% over budget |

Note: Under-spend (negative variance) does not trigger alerts — it's tracked for insight only.

## Usage Example

```python
from spend_analyzer import SpendAnalyzer

analyzer = SpendAnalyzer(trailing_months=6)
overspend = analyzer.overspend(contracts)
for c in overspend:
    print(c['vendor'], f"{c['latest_variance_pct']*100:.1f}% over", c['variance_severity'])
```

## Key Considerations

- Alert fires on latest month only — a one-month spike triggers the same as a sustained pattern
- `ytd_variance` is informational — it does not determine alert severity
- Trend direction uses a ±5% threshold relative to the oldest trailing value

# Skill: Utilization Tracking

**Module:** `agent/utilization_tracker.py`  
**Type:** License efficiency analysis

## What This Skill Does

Measures how efficiently each per-seat software license is being used by comparing active seats to purchased seats. Computes annual waste cost for underutilized contracts and flags those below configurable utilization thresholds.

## Inputs

- Contract records with `seats_purchased`, `seat_cost_monthly`, and `monthly` data containing `seats_active`

## Outputs

- `current_utilization_rate` — float 0–1 (active / purchased)
- `utilization_severity` — CRITICAL / HIGH / MEDIUM / LOW / None
- `wasted_seats` — integer count of unused seats
- `monthly_waste_cost` — $ value of unused seats per month
- `annual_waste_cost` — monthly waste × 12

## Alert Thresholds

| Severity | Utilization Rate |
|---|---|
| CRITICAL | < 30% |
| HIGH | 30–50% |
| MEDIUM | 50–70% |
| LOW | 70–80% |

## Usage Example

```python
from utilization_tracker import UtilizationTracker

tracker = UtilizationTracker()
underused = tracker.underutilized(contracts)
total_waste = tracker.total_annual_waste(contracts)
print(f"Total annual waste: ${total_waste:,.0f}")
for c in underused[:5]:
    print(c['vendor'], f"{c['current_utilization_rate']*100:.0f}%", f"${c['annual_waste_cost']:,.0f}/yr waste")
```

## Key Considerations

- Flat-fee licenses (seats_purchased = 1) are excluded from utilization alerts — there is no per-seat waste to measure
- `seats_active` is taken from the most recent monthly row only
- A utilization rate above 80% does not trigger any alert (considered healthy)
- Downgrading a license tier is the recommended remediation, not removing users

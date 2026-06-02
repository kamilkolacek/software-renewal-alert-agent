# Skill: Alerting

**Module:** `agent/alerter.py`  
**Type:** Unified alert aggregation

## What This Skill Does

Aggregates signals from all three monitoring dimensions (renewal, spend, utilization) into a single sorted list of `FiredAlert` objects, deduplicating by contract and ranking by severity.

## Inputs

- Enriched contract records (with monthly data attached)
- Optional reference date override

## Output — FiredAlert Dataclass

```python
@dataclass
class FiredAlert:
    alert_id: str         # e.g., "R0001", "S0002", "U0003"
    contract_id: str
    vendor: str
    product: str
    severity: str         # CRITICAL / HIGH / MEDIUM / LOW
    alert_type: str       # RENEWAL / SPEND_VARIANCE / UTILIZATION
    message: str          # Human-readable one-liner
    days_to_renewal: Optional[int]
    annual_value: float
    variance_pct: Optional[float]
    utilization_rate: Optional[float]
    auto_renew_risk: bool
    annual_waste: float
    department: str
    owner: str
```

## Alert ID Prefixes

| Prefix | Type |
|---|---|
| `R` | Renewal |
| `S` | Spend variance |
| `U` | Utilization |

## Usage Example

```python
from alerter import Alerter

alerter = Alerter(contracts)
summary = alerter.summary()
print(f"Total: {summary['total']} alerts")
print(f"CRITICAL: {summary['critical']}")
for a in summary['alerts'][:5]:
    print(f"[{a.severity}] {a.vendor} — {a.message}")
```

## Sorting

Alerts are sorted globally by severity (CRITICAL → HIGH → MEDIUM → LOW). Within a severity level, renewal alerts come before spend alerts, which come before utilization alerts.

## Key Considerations

- A single contract can fire multiple alerts (e.g., renewal AND utilization)
- Alert IDs are generated sequentially per evaluation run — they are not stable across runs
- The `evaluate()` method is stateless — safe to call multiple times
- To silence an alert, use the `SILENCED_ALERTS` dict (see `HUMAN_IN_THE_LOOP.md`)

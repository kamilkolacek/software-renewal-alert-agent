# Skill: Renewal Monitoring

**Module:** `agent/renewal_checker.py`  
**Type:** Temporal alerting

## What This Skill Does

Scans all software contracts and identifies which are approaching their renewal date within configurable windows (7 / 30 / 60 / 90 days). Additionally flags contracts where auto-renew is active and the cancellation notice period is imminent.

## Inputs

- List of contract records with `renewal_date`, `auto_renew`, `notice_days`
- Reference date (default: `date(2026, 6, 1)`)

## Outputs

- `days_to_renewal` — integer days until renewal date
- `renewal_severity` — CRITICAL / HIGH / MEDIUM / LOW / None
- `auto_renew_risk` — bool (auto-renew active AND within notice period)

## Alert Thresholds

| Severity | Days to Renewal |
|---|---|
| CRITICAL | ≤ 7 |
| HIGH | 8–30 |
| MEDIUM | 31–60 |
| LOW | 61–90 |

## Usage Example

```python
from renewal_checker import RenewalChecker
from datetime import date

checker = RenewalChecker(reference_date=date.today())
upcoming = checker.upcoming(contracts, days=90)
for c in upcoming:
    print(c['vendor'], c['days_to_renewal'], c['renewal_severity'])
```

## Key Considerations

- Contracts with `renewal_date` in the past (days < 0) are silently ignored
- `auto_renew_risk` is True only when auto_renew=True AND days ≤ notice_days
- Contracts beyond 90 days return `None` severity — no alert fired

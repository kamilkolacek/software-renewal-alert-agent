# Audit Log — Software Renewal Alert Agent

This file records all significant decisions, overrides, threshold changes, and agent configuration modifications. Append only — do not edit past entries.

---

## Entry Format

```
## [YYYY-MM-DD] — [Action Type] — [Author]
**Decision:** ...
**Reason:** ...
**Expiry / Review date:** ...
**Approved by:** ...
```

---

## 2026-06-01 — Initial Deployment — Kamil_K

**Decision:** Project initialized at v1.0.0. Synthetic dataset generated with seed=42.  
**Alert thresholds set:**
- Renewal CRITICAL: ≤ 7 days
- Renewal HIGH: 8–30 days
- Spend CRITICAL: > 30% over budget
- Utilization CRITICAL: < 30% utilization

**Data scope:** 84 contracts, 24 months (Jun 2024 – May 2026)  
**Reason:** Baseline configuration for startup/SMB SaaS portfolio management  
**Approved by:** Kamil_K

---

## Alert Threshold Change Log

| Date | Threshold | Old Value | New Value | Reason | Approver |
|---|---|---|---|---|---|
| 2026-06-01 | Initial | — | See above | Project launch | Kamil_K |

---

## Silenced Alerts Log

| Alert ID | Vendor | Reason | Silenced By | Expiry |
|---|---|---|---|---|
| — | — | — | — | — |

---

## Quarterly Audit Checklist

**Next review due:** 2026-09-01

- [ ] Review all alert threshold settings — still appropriate for portfolio?
- [ ] Check silenced alerts — have any expired without resolution?
- [ ] Verify data schema version matches codebase expectations
- [ ] Confirm HITL policy is still current (no new agent capabilities added?)
- [ ] Review waste report — any contracts to downsize before renewal?
- [ ] Verify test suite still passing at 42/42

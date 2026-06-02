# Human-in-the-Loop Policy — Software Renewal Alert Agent

## Purpose

This document defines where human oversight is mandatory in the renewal alert pipeline, what the agent must never do autonomously, and how to escalate or override automated outputs.

---

## Scope

Applies to:
- The alerting engine (`agent/alerter.py`)
- The renewal checker (`agent/renewal_checker.py`)
- The forecasting module (`agent/forecaster.py`)
- The report generator (`agent/report_generator.py`)
- Any future scheduled or automated execution of this codebase

---

## Decision Authority Matrix

| Decision | Agent Alone? | Human Required? | Escalation |
|---|---|---|---|
| Read / analyze contract data | ✅ Yes | No | — |
| Fire informational alerts | ✅ Yes | No | — |
| Generate Excel reports | ✅ Yes | No | — |
| Send alert notifications externally | ❌ No | Yes — always | IT lead |
| Cancel or modify a contract | ❌ No | Yes — always | Finance + Legal |
| Renew a contract | ❌ No | Yes — always | Contract owner + CFO |
| Silence or suppress an alert | ❌ No | Yes — written approval | Analytics lead |
| Change alert thresholds | ❌ No | Yes — review | Analytics lead |
| Publish spend data externally | ❌ No | Yes — always | Legal |
| Act on a spend forecast | ❌ No | Yes — always | CFO / leadership |
| Downgrade / cancel a vendor | ❌ No | Yes — always | VP Engineering + Finance |

---

## CRITICAL: What This Agent Must Never Do Autonomously

1. **Cancel or modify contracts** — The agent identifies renewal risk; it never triggers, cancels, or modifies any vendor contract without explicit human instruction.

2. **Act on forecasts as decisions** — Outputs from `forecaster.py` are projections only. No budget reallocation, vendor negotiation, or procurement decision should follow solely from agent output.

3. **Silence CRITICAL or HIGH alerts** — Suppression requires written approval from the metric owner, documented in `AUDIT.md` with an expiry date.

4. **Send external notifications** — Slack messages, emails, PagerDuty pages, or any external channel communication requires a human to review the alert first.

5. **Expose vendor spend data** — Even synthetic data in this repo should not be published externally (API, public dashboard, shared link) without human confirmation that no inadvertently real information is present.

---

## Alert Escalation Protocol

```
CRITICAL alert fired
  → Human review required IMMEDIATELY
  → Do not auto-remediate or take any contract action
  → Notify: contract owner + Finance lead
  → Acknowledge within 5 minutes
  → Document action taken in AUDIT.md

HIGH alert fired
  → Human review within 15 minutes
  → Notify: contract owner
  → Acknowledge before any automated response

MEDIUM alert fired
  → Human review within 24 hours
  → Log in GitHub Issues or ticketing system
  → No automated action

LOW alert fired
  → Review at next scheduled review cycle
  → Log only
```

---

## Forecast Disclaimer

All outputs from `agent/forecaster.py` carry this implicit disclaimer:

> *These projections are based on synthetic data generated with a fixed random seed. They do not represent real business performance and are not suitable for financial reporting, investor communications, or procurement decisions without independent human analysis.*

Any use of forecast outputs in presentations, documents, or communications must include this or an equivalent statement.

---

## Override Procedures

### Override an Alert Threshold
1. Open a GitHub Issue documenting the proposed change and reason
2. Get approval from Analytics Lead (documented in issue)
3. Update `config.py` thresholds in a PR with the issue linked
4. Record in `AUDIT.md` with approver and effective date

### Silence a Specific Alert
```python
# In alerter.py, add to SILENCED_ALERTS with expiry
SILENCED_ALERTS = {
    "C001": {"reason": "Contract under renegotiation", "expiry": "2026-07-01", "approver": "alice@"},
}
```
Override must be:
1. Time-limited (max 30 days)
2. Documented in `AUDIT.md` with approver + expiry
3. Reviewed at quarterly audit

---

## Human Review Checkpoints

These actions require a human checkpoint before the agent proceeds (in any future automated/scheduled version):

- [ ] Before sending any notification to external channels (Slack, email, PagerDuty)
- [ ] Before writing output files to shared or production storage
- [ ] After any change to alert thresholds or metric definitions
- [ ] After any schema change (`contract_id` field additions, type changes)
- [ ] Before any renewal decision is made on a contract flagged CRITICAL

---

## Accountability

| Role | Responsibility |
|---|---|
| Contract Owner | Approves all renewal / cancellation decisions for their vendor |
| Analytics Lead | Owns alert thresholds, override approvals, quarterly audit |
| Finance Lead | Final authority on spend decisions and budget adjustments |
| IT Lead | Approves external notification integrations |
| Project Lead (Kamil_K) | Final override authority for all policy decisions |

---

## Version History

| Date | Change | Author |
|---|---|---|
| 2026-06-01 | Initial policy — v1.0 | Kamil_K |

---

*Review this policy at every major version bump or whenever the agent gains new capabilities (scheduled runs, external integrations, API connections).*

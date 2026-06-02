# Bug Reporting — Software Renewal Alert Agent

## How to Report a Bug

1. **Check existing issues** at the GitHub repo before opening a new one
2. **Open a GitHub Issue** with the label `bug`
3. **Use the template below** — incomplete reports slow resolution

---

## Bug Report Template

```
**Title:** [Short description — e.g., "Renewal checker fires CRITICAL for past-due contracts"]

**Module affected:** [e.g., renewal_checker.py, alerter.py, dashboard]

**Steps to reproduce:**
1.
2.
3.

**Expected behavior:**

**Actual behavior:**

**Error message / traceback (if any):**
[paste here]

**Environment:**
- Python version:
- openpyxl version:
- OS:
- Ref date (RENEWAL_REF_DATE):

**Data context:**
[Describe the contract record(s) that triggered the issue, redacting any sensitive info]
```

---

## Severity Labels

| Label | Use for |
|---|---|
| `critical` | Agent crashes or produces dangerously wrong alerts |
| `high` | Wrong alert severity, missing alerts for real renewals |
| `medium` | Incorrect spend variance, off utilization rates |
| `low` | UI issues, cosmetic dashboard bugs, minor narrative errors |
| `enhancement` | Feature requests, not bugs |

---

## Known Limitations

- `utilization_rate` for flat-fee licenses (seats=1) is always reported as 100% — this is correct behavior, not a bug
- Forecast accuracy degrades if trailing history is fewer than 3 months
- The dashboard alert table shows the top 20 of 77 alerts — this is by design (see `ALERTS` array in `index.html`)
- Dates in `software_contracts.xlsx` are stored as ISO strings (not Excel date cells) — openpyxl reads them as strings; `data_loader.py` parses them explicitly

---

## Security Bugs

Report security vulnerabilities privately — see [SECURITY.md](SECURITY.md). Do NOT open a public GitHub Issue for security bugs.

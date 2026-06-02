# Error Handling — Software Renewal Alert Agent

## Philosophy

- Fail loudly at system boundaries (file I/O, data loading), fail silently on individual record errors
- All division operations use `_safe_div()` — never raise ZeroDivisionError
- Date parsing failures return `None`, not exceptions — the caller decides whether to skip or alert
- Missing fields in contract records are treated as `0` or `None`, not errors

---

## Error Categories

### E1 — Data Load Errors

| Code | Cause | Handling |
|---|---|---|
| E1-001 | File not found | Raise `FileNotFoundError` with descriptive message |
| E1-002 | Invalid Excel format | Raise `openpyxl.InvalidFileException` |
| E1-003 | Missing required sheet | Caught by `schema.py`, logs list of missing sheets |
| E1-004 | Missing required column | Caught by `schema.py`, lists missing column names |
| E1-005 | Empty data file | `DataLoader.load()` returns empty list |

### E2 — Computation Errors

| Code | Cause | Handling |
|---|---|---|
| E2-001 | Zero forecast for variance | `_safe_div()` returns `0.0` |
| E2-002 | Zero seats for utilization | Returns `None` — no alert fired |
| E2-003 | Null renewal date | `days_to_renewal()` returns `None` — no alert fired |
| E2-004 | Insufficient history for forecast | Returns `[0.0] * n` — no projection made |
| E2-005 | Negative forecasted spend | Clamped to `0.0` |

### E3 — Output Errors

| Code | Cause | Handling |
|---|---|---|
| E3-001 | Output directory missing | `os.makedirs()` creates it |
| E3-002 | File permission denied | Propagates — log and alert operator |
| E3-003 | Excel write failure | Propagates — partial file deleted |

---

## Safe Division Pattern

All modules use the same guard:

```python
def _safe_div(num: float, denom: float, fallback: float = 0.0) -> float:
    return num / denom if denom != 0 else fallback
```

---

## Logging

All errors are logged to `logs/app.log` using Python's `logging` module:

```python
import logging
logging.basicConfig(
    filename='logs/app.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
```

Log levels:
- `DEBUG` — internal computation steps (disabled by default)
- `INFO` — data loaded, reports generated, alert count
- `WARNING` — missing optional fields, zero-division guards triggered
- `ERROR` — file not found, schema validation failure
- `CRITICAL` — unrecoverable errors preventing agent from running

---

## Schema Validation Before Processing

Always validate data before processing:

```bash
python3 agent/schema.py data/software_contracts.xlsx
# Must exit 0 before running report_generator.py
```

---

## Recovery Procedures

**Corrupted data file**
1. Run `make data` to regenerate from synthetic generator
2. If using real data, restore from last known-good backup
3. Re-run `make validate` before proceeding

**Partial output file**
1. Delete the partial file from `outputs/`
2. Re-run `make outputs` — all 4 reports are regenerated atomically

**Alert engine crash**
1. Check `logs/app.log` for the specific exception
2. Verify all required contract fields are present via schema validation
3. Isolate the offending contract record and fix data upstream

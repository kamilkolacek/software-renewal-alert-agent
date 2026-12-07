# Instructions — Software Renewal Alert Agent

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.10+ | Required for agent modules only |
| openpyxl | ≥ 3.1 | Only external dependency |
| Browser | Any modern | Chrome/Firefox/Safari for dashboard |
| Git | Any | For cloning |

No Node.js, no npm, no build step, no API keys.

---

## 1. Clone

```bash
git clone https://github.com/kamilkolacek/software-renewal-alert-agent.git
cd software-renewal-alert-agent
```

---

## 2. View the Dashboard (No Setup Required)

```bash
open dashboard/index.html
```

Or serve locally:
```bash
python3 -m http.server 8080
# Visit http://localhost:8080/dashboard/
```

The dashboard is self-contained — all data is embedded inline. Internet needed only for Chart.js CDN on first load.

---

## 3. Install Agent Dependencies (Optional)

Only needed to regenerate data, run the agent modules or run the tests.

```bash
pip install "openpyxl>=3.1"
```

---

## 4. Regenerate Synthetic Data

```bash
make data
# or manually:
python3 data/synthetic_contracts.py
```

Produces `data/software_contracts.xlsx` — 84 contracts × 24 months = 2,016 rows. Reproducible with seed=42.

---

## 5. Generate Excel Reports

```bash
make outputs
# or manually:
python3 agent/report_generator.py
```

Writes 4 files to `outputs/`:
- `alerts_report.xlsx` — all 77 alerts with severity coloring
- `renewal_calendar.xlsx` — 84 contracts sorted by renewal urgency
- `vendor_spend_report.xlsx` — monthly actuals vs forecast by vendor
- `utilization_report.xlsx` — license utilization + waste cost

---

## 6. Validate Data Schema

```bash
make validate
# or:
python3 agent/schema.py data/software_contracts.xlsx
```

---

## 7. Run Tests

```bash
make test
# or individually:
python3 agent/tests/test_data_loader.py
python3 agent/tests/test_renewal_checker.py
python3 agent/tests/test_spend_analyzer.py
python3 agent/tests/test_utilization_tracker.py
python3 agent/tests/test_alerter.py
python3 agent/tests/test_reporter.py
python3 agent/tests/test_forecaster.py
```

All 42 tests should pass.

---

## 8. Run a Quick Alert Check

```bash
make alerts
```

Prints the top 10 alerts to stdout from the command line.

---

## Key Files

| File / Folder | Purpose |
|---|---|
| `dashboard/index.html` | Interactive 4-tab dark-mode dashboard |
| `data/software_contracts.xlsx` | 2,016-row synthetic dataset |
| `data/synthetic_contracts.py` | Data generator (seed=42) |
| `agent/data_loader.py` | Excel ingestion |
| `agent/renewal_checker.py` | 30/60/90-day renewal detection |
| `agent/spend_analyzer.py` | Actuals vs forecast variance |
| `agent/utilization_tracker.py` | License seat utilization |
| `agent/alerter.py` | Unified 18-rule alert engine |
| `agent/reporter.py` | Plain-English narratives |
| `agent/forecaster.py` | Linear spend forecasting |
| `agent/report_generator.py` | Excel output writer |
| `agent/schema.py` | Data validation CLI |
| `agent/config.py` | Environment-variable config |
| `outputs/` | All generated Excel reports |
| `skills/` | Agent capability definitions |
| `logs/` | Runtime log output |

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `RENEWAL_DATA_PATH` | `data/software_contracts.xlsx` | Path to contract data |
| `RENEWAL_OUTPUT_DIR` | `outputs` | Output directory |
| `RENEWAL_LOG_DIR` | `logs` | Log directory |
| `LOG_LEVEL` | `INFO` | Logging verbosity |
| `RENEWAL_REF_DATE` | `2026-06-01` | Reference date (YYYY-MM-DD) |
| `RENEWAL_FORECAST_MONTHS` | `6` | Months to forecast ahead |

---

## Makefile Targets

```
make data       — Regenerate software_contracts.xlsx
make validate   — Validate data schema
make outputs    — Generate all Excel reports in outputs/
make test       — Run all 42 tests
make alerts     — Print top 10 alerts to stdout
make dashboard  — Open dashboard in browser
make serve      — Start local HTTP server on :8080
make clean      — Remove __pycache__ and .pyc files
make all        — Full pipeline: data → validate → outputs → test
```

---

## Troubleshooting

**Dashboard shows blank charts**
- Ensure internet connection (Chart.js CDN loads once on first visit)
- Try `make serve` and visit `http://localhost:8080/dashboard/` instead of `file://`
- Check browser console for errors prefixed `[Chart.js]`

**ImportError on agent modules**
- Run from repo root: `python3 agent/data_loader.py` (not from inside `agent/`)
- Or set `PYTHONPATH`: `PYTHONPATH=agent python3 agent/report_generator.py`

**FileNotFoundError on tests**
- Run tests from repo root, not from `agent/tests/`

**openpyxl not found**
- Run: `pip install "openpyxl>=3.1"`

---

*For bugs → [BUG_REPORTING.md](BUG_REPORTING.md) · Security issues → [SECURITY.md](SECURITY.md)*

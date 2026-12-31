# Software Renewal Alert Agent

> Proactive SaaS contract management for startups and SMBs. Never miss a renewal, overspend a budget, or pay for unused seats again.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![Tests](https://img.shields.io/badge/tests-42%20passing-brightgreen.svg)](#testing)

---

## Watch It Run

**[Watch the narrated step-by-step video (2 min 12 s)](media/Software%20Renewal%20Alert%20Agent%20Step-by-Step%20Video.mp4)**

The agent works through one portfolio run for FlowSync, a fictional company, as of June 1, 2026: it loads the contract register, finds renewals in the next 30 to 90 days, compares May spend with budget, counts unused seats, ranks the alerts, forecasts six months of spend and writes the Excel reports for people to review. The screens are mock-ups of the repo's synthetic sample data, every figure comes from a fresh run of the agent's own modules, and contract-owner emails are masked. Narration by the open-source Kokoro voice model (Apache 2.0).

---

## What It Does

The Software Renewal Alert Agent monitors your SaaS portfolio and fires alerts across three dimensions:

| Alert Type | What It Catches |
|---|---|
| **Renewal Risk** | Contracts expiring in 30 / 60 / 90 days with auto-renew clauses |
| **Spend Variance** | Actuals vs. forecast deviations beyond configurable thresholds |
| **Utilization Waste** | Paid seats or licenses with low or zero active usage |

---

## Key Metrics (Synthetic Dataset)

| Metric | Value |
|---|---|
| Software vendors tracked | 84 |
| Contracts monitored | 84 |
| Months of spend data | 24 (Jun 2024 – May 2026) |
| Dataset rows | 2,016 |
| Total annual SaaS spend | ~$2.46M |
| Active alerts (Jun 1, 2026 run) | 77 |
| CRITICAL alerts | 6 |
| HIGH alerts | 12 |
| Avg. license utilization | 83% |

---

## Project Structure

```
software-renewal-alert-agent/
├── agent/                      # Core agent modules
│   ├── config.py               # Centralized configuration
│   ├── schema.py               # Data validation
│   ├── data_loader.py          # Excel/JSON data ingestion
│   ├── renewal_checker.py      # Renewal window detection
│   ├── spend_analyzer.py       # Actuals vs forecast analysis
│   ├── utilization_tracker.py  # License utilization analysis
│   ├── alerter.py              # Unified alert engine (18 rules)
│   ├── reporter.py             # Plain-English narratives
│   ├── forecaster.py           # 3/6-month spend forecasting
│   ├── report_generator.py     # Excel output generation
│   └── tests/                  # 42 unit tests
├── data/
│   ├── synthetic_contracts.py  # Synthetic data generator
│   └── software_contracts.xlsx # 2,016-row dataset
├── dashboard/
│   └── index.html              # Interactive dark-mode dashboard
├── docs/
│   └── executive_deck.html     # Board-ready presentation
├── client docs/                # Memos, board and pitch decks, dashboard PDF, guide
├── outputs/                    # All generated reports
│   ├── vendor_spend_report.xlsx
│   ├── renewal_calendar.xlsx
│   ├── alerts_report.xlsx
│   └── utilization_report.xlsx
├── skills/                     # Agent capability definitions
├── logs/                       # Runtime logs
└── Makefile                    # Workflow shortcuts
```

---

## Quick Start

```bash
git clone https://github.com/kamilkolacek/software-renewal-alert-agent.git
cd software-renewal-alert-agent

# Open interactive dashboard (no setup required)
open dashboard/index.html

# Install dependencies (only needed to regenerate data or outputs, or run tests)
pip install "openpyxl>=3.1"

# Regenerate all outputs
make all
```

See [INSTRUCTIONS.md](INSTRUCTIONS.md) for full setup guide.

---

## Dashboard

The interactive dashboard (`dashboard/index.html`) is fully self-contained — open it directly in any browser.

**Tabs:**
- **Alerts** — Live alert feed by severity with filters
- **Renewals** — 90-day renewal calendar with contract details
- **Spend** — Monthly actuals vs forecast by vendor and category
- **Utilization** — License efficiency heatmap and waste analysis

---

## Client docs

[`client docs/`](client%20docs/) holds consulting materials built from a fresh run on the sample data, each as a PDF: an executive memo to the CFO, a controls and risk memo, a board presentation, a two-page renewal dashboard, a client pitch deck with a 4-week pilot, and an overview and instructions guide. The decks are also editable PowerPoint, and the folder's README lists the differences found between the run and figures elsewhere in the repository.

---

## Agent Modules

| Module | Purpose |
|---|---|
| `renewal_checker.py` | Detects contracts in 30/60/90-day windows; flags auto-renew lock-in |
| `spend_analyzer.py` | Computes variance, MoM trend, and cumulative YTD delta |
| `utilization_tracker.py` | Calculates utilization rate; identifies zero-use seats |
| `alerter.py` | 18-rule engine producing `FiredAlert` objects with severity + context |
| `forecaster.py` | Linear + seasonal spend projections for 3 and 6-month horizons |
| `reporter.py` | Template narratives for each alert type |

---

## Alert Severity Levels

| Severity | Renewal Window | Spend Variance | Utilization |
|---|---|---|---|
| CRITICAL | ≤ 7 days | > 30% over | < 30% |
| HIGH | 8–30 days | 20–30% over | 30–50% |
| MEDIUM | 31–60 days | 10–20% over | 50–70% |
| LOW | 61–90 days | 5–10% over | 70–80% |

---

## Testing

```bash
make test
# All 42 tests should pass
```

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| Python | ≥ 3.10 | Runtime |
| openpyxl | ≥ 3.1 | Excel I/O |

No API keys. No external services. No build step.

---

## License

[MIT](LICENSE) — Kamil_K, 2026

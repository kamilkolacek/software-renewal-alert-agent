# Version Control — Software Renewal Alert Agent

## Versioning Scheme

Follows [Semantic Versioning](https://semver.org): `MAJOR.MINOR.PATCH`

- **MAJOR** — Breaking changes to data schema, alert rule API, or module interfaces
- **MINOR** — New features (new alert types, new output formats, new modules)
- **PATCH** — Bug fixes, documentation updates, test additions

---

## Changelog

### v1.0.0 — 2026-06-01

**Initial release.**

#### Added
- Synthetic B2C SaaS contract dataset (84 vendors, 24 months, 2,016 rows, seed=42)
- `data_loader.py` — Excel ingestion with contract + monthly data merging
- `renewal_checker.py` — 30/60/90-day renewal window detection with auto-renew risk
- `spend_analyzer.py` — Monthly variance analysis with trend direction
- `utilization_tracker.py` — Per-seat utilization and waste cost calculation
- `alerter.py` — Unified alert engine (RENEWAL, SPEND_VARIANCE, UTILIZATION types)
- `reporter.py` — Plain-English narrative generation
- `forecaster.py` — OLS linear spend forecasting with P10/P50/P90 portfolio bands
- `report_generator.py` — Excel report writer (4 output reports)
- `schema.py` — Data validation CLI
- `config.py` — Environment-variable configuration
- Interactive dark-mode dashboard (`dashboard/index.html`) — 4 tabs, 10+ charts
- Full test suite — 42 tests across 7 modules (100% passing)
- Output reports: `alerts_report.xlsx`, `renewal_calendar.xlsx`, `vendor_spend_report.xlsx`, `utilization_report.xlsx`
- Documentation: `CLAUDE.md`, `README.md`, `INSTRUCTIONS.md`, `HUMAN_IN_THE_LOOP.md`, `ERROR_HANDLING.md`, `BUG_REPORTING.md`, `SECURITY.md`, `AUDIT.md`, `VERSION_CONTROL.md`
- Skills: `renewal_monitoring.md`, `spend_analysis.md`, `utilization_tracking.md`, `alerting.md`, `reporting.md`
- MIT License

---

## Commit Convention

All commits follow [Conventional Commits](https://www.conventionalcommits.org/):

| Prefix | Usage |
|---|---|
| `feat:` | New feature or module |
| `fix:` | Bug fix |
| `data:` | Synthetic data changes |
| `docs:` | Documentation only |
| `test:` | Test additions or fixes |
| `chore:` | Build, CI, tooling changes |
| `refactor:` | Code restructure without behavior change |
| `style:` | Dashboard CSS/UI changes |

---

## Branch Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable, tagged releases |
| `dev` | Active development |
| `feat/*` | New features |
| `fix/*` | Bug fixes |
| `data/*` | Data schema or generator changes |

---

## Tag Policy

- `v1.0.0` — initial release
- Tags pushed only from `main` after all tests pass
- Format: `git tag -a v1.0.0 -m "Release v1.0.0"`

---

## Schema Version History

| Version | Date | Changes |
|---|---|---|
| 1.0 | 2026-06-01 | Initial schema — 84 contracts, 24 months |

Schema version is tracked in `data/software_contracts.xlsx` (Contracts sheet, metadata row) and validated by `agent/schema.py`.

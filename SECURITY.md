# Security Policy — Software Renewal Alert Agent

## Reporting a Vulnerability

**Do NOT open a public GitHub Issue for security vulnerabilities.**

Email: kamil7@yahoo.com  
Subject line: `[SECURITY] software-renewal-alert-agent — <brief description>`

Expected response: within 48 hours.

---

## Scope

| In Scope | Out of Scope |
|---|---|
| Code in this repo that handles file I/O | Third-party libraries (openpyxl, Chart.js) |
| Data handling in agent modules | CDN delivery of Chart.js |
| Excel parsing logic | Operating system / Python runtime |
| Dashboard HTML (XSS risks) | Synthetic data content |

---

## Security Considerations

### File Handling

- `DataLoader` reads only `.xlsx` files specified by `RENEWAL_DATA_PATH`
- No file path is constructed from user input in the current codebase
- `os.makedirs` uses explicit paths, not user-controlled strings

### Data

- All data is synthetic (seed=42) — no real PII, contracts, or financial data
- If you adapt this for real contract data, ensure: encryption at rest, access control on the Excel file, no committing of real data to Git

### Dashboard

- The dashboard is a static HTML file with no server, no cookies, no auth
- All data is embedded inline — there is no API call that could expose data
- Chart.js is loaded from CDN with `integrity` (SRI) attribute to prevent supply chain attacks:
  ```html
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"
          integrity="sha256-oWAQAKlq7TBggJf9HJnNIOtANJPO9z5I4XEDxfVyU0="
          crossorigin="anonymous"></script>
  ```

### No Network Calls in Agent

The Python agent makes **zero** outbound network requests. It reads local files and writes local files only. There is no HTTP client, no API key, no webhook.

---

## If You Extend This Agent

Before connecting to external systems, consider:

1. **Authentication** — any outbound notification channel (Slack, email) needs OAuth or API key management; use environment variables, never hardcode
2. **Input validation** — if ingesting real contract data from external sources, validate all fields against the schema before processing
3. **Access control** — the output Excel files may contain sensitive spend data; restrict filesystem access accordingly
4. **Audit trail** — all agent actions involving real contracts should be logged to `AUDIT.md` or an append-only log store

---

## Supported Versions

| Version | Supported |
|---|---|
| v1.0.x (current) | ✅ Yes |
| < v1.0 | ❌ No |

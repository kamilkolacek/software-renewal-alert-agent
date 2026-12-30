# Controls and Risk Memo: Software Renewal Alert Agent

Dec 30, 2026 · Kamil Kolacek

**To:** [Client Name] Controller, Procurement, IT and Internal Audit
**From:** Kamil Kolacek
**Re:** Control design of the software renewal alert agent ahead of a pilot

*This memo assesses control design only, on synthetic sample data for the fictional FlowSync. It is not an audit opinion, legal advice or procurement advice.*

The software renewal alert agent is a monitoring tool. It reads a contract register and a monthly spend and seat file, ranks every contract by how soon it renews, how far it ran over forecast last month and how many paid seats sit unused, and writes four Excel workbooks for people to review. It cannot renew, cancel or change a contract, send a notice to a vendor, message a contract owner or change its own thresholds; all of those stay with people. The arithmetic is plain Python with one dependency and no network access, and no AI model takes part in the calculation. The main risks are not in what it does but in what it misses: it keys alerts to renewal dates rather than notice dates, it runs as of a fixed date (Jun 1, 2026) whatever the day, it cannot see usage on flat-fee contracts, and the register and spend file it trusts are not tied to the ledger. Each of these needs fixing before it runs on a client's own data.

## Where the agent sits in the software spend cycle

| Step | Who | What happens | Stops the run if |
| --- | --- | --- | --- |
| 1. Register upkeep | Procurement and contract owners | Contract register: vendor, owner, seats, seat price, renewal date, notice days, auto-renew, annual value | Outside the agent |
| 2. Spend and seat feed | Accounts payable, IT admins | Monthly forecast, actual spend and active seats per contract | Outside the agent |
| 3. Schema check | Python (`make validate`) | Required sheets and columns present; minimum row counts | A sheet or column is missing. Values are not checked |
| 4. Load | Python | Reads both sheets, attaches 24 months of history to each contract, reads auto-renew as a true yes or no | An auto-renew value is not a recognised yes or no |
| 5. Evaluate | Python | Days to renewal and the 7, 30, 60 and 90-day windows; auto-renew locked; last month's spend variance; last month's seat use and unused-seat cost; a six-month spend projection | Not a stop |
| 6. Report | Python (`make outputs`) | Four workbooks: alerts, renewal calendar, vendor spend, utilization | Not a stop |
| 7. Review | Finance or procurement analyst | Works the alerts, critical first; confirms facts with contract owners | Outside the agent |
| 8. Decide and act | Contract owner, CFO, Legal | Renew, renegotiate seats, give notice or cancel | Outside the agent |

## Control matrix

| Objective | Risk | Control in the agent | Control the client adds | Evidence |
| --- | --- | --- | --- | --- |
| No unwanted auto-renewal | A contract renews by itself because notice was not given in time | Every contract within 90 days of renewal is alerted; "auto-renew locked" is shown once the notice period has started | Procurement keeps a notice-date calendar until the agent alerts on notice dates (gap 1) | alerts_report.xlsx, renewal_calendar.xlsx |
| Correct auto-renew flags | A "No" in the register is read as yes, or a typo passes silently | Flags are read as true yes or no values; an unrecognised value stops the load (fixed and tested in Dec 2026) | Register owner reviews new and changed contracts monthly | test_data_loader.py, test_reporter.py |
| Complete register | A contract is missing, or its renewal date is stale | Schema check on sheets and columns | Procurement reconciles the register to AP vendors paid each quarter; any contract past its renewal date is reviewed (the agent drops it silently, gap 7) | Register sign-off |
| Accurate spend | The spend file does not match what was paid | None: the file is trusted as given | AP ties monthly actual spend to the ledger before each run (gap 6) | Tie-out by AP |
| Accurate seat use | Active seats overstate or understate real use | Utilization is last month's active seats over seats bought | IT admins export active seats from each tool's admin console on the same date | Utilization report |
| Thresholds as approved | A threshold changes without approval | Thresholds are fixed in code; changing one needs a code change and a pull request | Approve threshold changes in AUDIT.md before merging (see gap 2: the config file does not drive them) | AUDIT.md, git history |
| Alerts reach the owner | A critical alert sits unread | Alerts sorted by severity; each names the department and owner | The analyst routes every critical and high alert within one business day; HUMAN_IN_THE_LOOP.md sets response times | Alert review log (client) |
| No unauthorized action | A renewal, cancellation or notice goes out on the agent's word | Files only; no email, vendor or ERP connection | Contract owner and CFO approve every renewal and cancellation; Legal sends notices | HUMAN_IN_THE_LOOP.md |
| Reproducible results | A rerun gives different numbers | Same inputs give the same outputs; 68 unit tests run on the real sample file | Archive each month's inputs and outputs (gap 4) | Test runs, archived outputs |

## Segregation of duties

| Role | Does | Must not |
| --- | --- | --- |
| Register owner (procurement) | Keeps contracts, dates, notice terms and seat counts current | Approve their own changes to thresholds |
| Preparer (finance or procurement analyst) | Gathers the feeds, runs the agent, works the alerts, routes them to owners | Approve a renewal or cancellation |
| Contract owner | Confirms the seats and service they need; recommends renew, resize or cancel | Sign a renewal above their authority |
| Approver (CFO or delegate) | Approves renewals, cancellations and threshold changes | Prepare the same month's run |
| Legal | Sends notices of non-renewal and reviews terms | Rely on the agent's dates without the contract |

## Data handling

| Step | Where it runs | What leaves the machine |
| --- | --- | --- |
| Schema check, load, evaluation, forecast, workbooks | Locally, Python with openpyxl, no network calls, no API key | Nothing |
| Running or summarising it with Claude Code (optional) | A Claude Code session on the same machine | Whatever files the session opens, which can include vendor prices and contract owners' email addresses, sent to Anthropic's model under the client's Claude account terms |

Vendor pricing is commercially confidential, and many software contracts forbid sharing their terms. The outputs also carry each contract owner's work email. Real registers and outputs belong in a private copy of the repository, never the public one, and the client should confirm that its AI policy allows contract data in a Claude session before using one.

## Audit trail

| Recorded today | Where |
| --- | --- |
| Every alert with its severity, type, days to renewal, variance, utilization, unused-seat cost and owner | alerts_report.xlsx |
| Every contract sorted by days to renewal, with auto-renew and notice days | renewal_calendar.xlsx |
| 24 months of forecast and actual spend per contract, monthly totals and category totals | vendor_spend_report.xlsx |
| Seats bought and used, utilization and unused-seat cost per contract | utilization_report.xlsx |
| Threshold changes and silenced alerts (manual, by policy) | AUDIT.md |

| Not recorded today | Why it matters |
| --- | --- |
| When the run happened, on which input files, with which thresholds | Nothing is written to `logs/`; each run overwrites `outputs/` |
| Who reviewed each alert and what was decided | Needs a review log outside the agent |
| Silenced alerts | HUMAN_IN_THE_LOOP.md describes a silencing list in the code; it does not exist, so nothing can be silenced, and no expiry is enforced |

## AI-specific risks

The calculation has no AI step, which removes the usual model risks from the numbers themselves. The risks sit where an AI assistant is used around the agent: running it, summarising its output or editing its code.

| Risk | How it could happen | Mitigation in the design | Residual risk |
| --- | --- | --- | --- |
| Restated figures drift from the run | A summary, deck or README repeats an old or misread number | Every figure can be checked against the four workbooks | Real: the repository's own README still says 42 tests when 68 run, and its alert and spend figures had to be corrected to match the run in December 2026. Check every figure in a summary against the run |
| Code change alters results | An assistant edits a threshold or a check while "fixing" something | Tests on the real sample file; changes go through pull requests | Moderate. Require a reviewer for any change under `agent/`, and record threshold changes in AUDIT.md |
| Instructions hidden in data | A vendor name, product or owner field contains text meant to steer an assistant reading the outputs | The calculation ignores free text | Low; reviewers should flag any register text that reads like an instruction |
| Spreadsheet formulas in text | A vendor or product name starting with = is written into Excel and runs as a formula | None today | Low on a controlled register; escape leading =, +, - and @ before writing (gap 10) |

## Gaps and remediation

| # | Gap | Status | Control now | Next step | Needed by |
| --- | --- | --- | --- | --- | --- |
| 1 | Alerts key to renewal dates, not notice dates | Open | 90-day window; "locked" shown once notice has started | Alert on the notice date with a lead time, and show the notice date in every renewal alert. In the sample, a 90-day notice contract first appears on its notice date (Marketo, $67,200, Aug 26); 13 contracts have 90-day notice | Pilot |
| 2 | Configuration is not used | Open | Thresholds and the Jun 1, 2026 reference date are fixed in the code | Wire `config.py` (thresholds, paths, reference date, the RENEWAL_ environment variables in INSTRUCTIONS.md) into every module; default the reference date to the run date. Today a run on live data would count days from Jun 1, 2026 | Pilot |
| 3 | Utilization cannot see flat-fee contracts | Open | 36 flat-fee contracts, $1,977,840 a year, are recorded as one seat fully used | Add usage measures (spend commitments, compute or license entitlements) for the largest flat-fee contracts | Pilot |
| 4 | No run log; outputs overwritten | Open | Workbooks in `outputs/` | Write a run log (time, input file hashes, thresholds, counts) and archive outputs per run date | Pilot |
| 5 | Spend alerts on one month, with no dollar floor | Open | 31 alerts in May worth $7,087 together | Add a dollar floor and a two-month persistence rule; keep percent-only alerts as low | Pilot |
| 6 | Spend not tied to the ledger | Open | Spend file trusted as given; last 12 months' actual spend is 7.2% above contract value | AP ties monthly spend to the GL before each run; explain usage and overage charges | Pilot |
| 7 | Contracts past their renewal date get no alert | Open | None in the sample | Alert on any contract whose renewal date has passed without a register update | Pilot |
| 8 | Alerts are not grouped by contract | Open | 20 contracts carry two or three alerts (skill file says they are de-duplicated) | One line per contract with all its signals | Production |
| 9 | Silencing is described but not built | Open | Nothing can be silenced | Build silencing with approver, reason and a 30-day expiry, logged to AUDIT.md | Production |
| 10 | Excel text is not escaped | Open | Register is controlled | Escape leading =, +, - and @ in text cells | Pilot |
| 11 | Unused-seat cost ignores contract terms | By design | Unused seats times monthly seat price times 12 | Show the next date seats can be cut, from the contract | Production |
| 12 | Forecast range is a fixed plus or minus 8% | By design | Labelled as P10 and P90 | Relabel as low and high cases, or derive the range from history | Production |

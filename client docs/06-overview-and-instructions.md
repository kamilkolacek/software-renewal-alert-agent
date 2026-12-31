# Overview and Instructions: Software Renewal Alert Agent

Dec 30, 2026 · Kamil Kolacek

*A guide for the finance or procurement team that runs the agent each month: what it does, what to prepare, how to run it, how to read what it produces and what it cannot do. Every example uses the synthetic sample data for the fictional FlowSync, as of Jun 1, 2026.*

## What it is

The software renewal alert agent watches a company's software contracts on three fronts and ranks what needs attention:

- **Renewals**: every contract that renews in the next 90 days, in 7, 30, 60 and 90-day windows, and whether an auto-renewing contract is already inside its notice period ("auto-renew locked").
- **Spend**: each contract's actual spend last month against its forecast, alerting at more than 5%, 10%, 20% and 30% over.
- **Seats**: each per-seat contract's active seats last month against seats bought, alerting under 80%, 70%, 50% and 30% use, with the yearly cost of the unused seats.

It also projects the next six months of spend from each contract's trend. Everything is plain Python with one library (openpyxl); there is no AI model in the calculation and no network access. People decide everything that follows: the agent writes workbooks and nothing else.

## Who does what each month

| Role | Each month |
| --- | --- |
| Register owner (procurement) | Adds new contracts, updates renewal dates, notice terms, auto-renew and seat counts |
| AP and IT admins | Provide last month's actual spend per contract and active seats from each tool's admin console |
| Preparer (finance or procurement analyst) | Builds the input workbook, runs the agent, works the alerts, routes them to owners |
| Contract owners | Confirm the seats and service they need before each renewal |
| CFO or delegate | Approves renewals, seat changes and cancellations |

## When to run it

Once a month, after AP has closed the month's spend, and before the first notice date that falls in the coming 30 days. On the sample, the run date is Jun 1, 2026 and the data runs to May 2026. The run date is fixed in the code today (gap 2 in the controls memo); on a client's data it has to be set to the actual run date first.

## What to prepare

One workbook, `data/software_contracts.xlsx`, with two required sheets. On a real engagement it lives in a private copy of the repository.

| Sheet | One row per | Fields | Where it usually comes from |
| --- | --- | --- | --- |
| Contracts | Contract | contract_id, vendor, product, category, department, owner, seats_purchased, seat_cost_monthly, contract_start, contract_end, renewal_date, notice_days, auto_renew (Yes or No), contract_type, annual_value | The contract register or procurement tool |
| Monthly_Spend | Contract and month | contract_id, vendor, product, month_label, year, month, budget_forecast, actual_spend, variance, variance_pct, seats_active, utilization_rate | AP or the ledger for spend; the budget for forecast; admin consoles for seats |

A flat-fee contract is entered as one seat; the agent then treats it as fully used. The sample has 84 contracts and 24 months, 2,016 monthly rows.

## How to run it

You need Python 3.10 or later and openpyxl 3.1 or later.

```
# 1. Get the code
git clone https://github.com/kamilkolacek/software-renewal-alert-agent.git
cd software-renewal-alert-agent

# 2. Check the workbook has the sheets and columns the agent needs
make validate

# 3. Run the tests on the sample data (68 tests in 7 suites)
make test

# 4. Write the four workbooks to outputs/
make outputs

# 5. Optional: print the top 10 alerts to the screen
make alerts
```

`make data` rebuilds the synthetic sample workbook from its generator; never run it over a client's workbook. `make all` runs data, validate, outputs and test in that order, so it too rebuilds the sample.

## The four workbooks it writes

| File | Read it for | On the sample |
| --- | --- | --- |
| alerts_report.xlsx | Start here. Every alert, critical first, with type, days to renewal, variance, utilization, auto-renew locked, department and owner | 77 alerts: 6 critical, 12 high, 27 medium, 32 low |
| renewal_calendar.xlsx | Every contract by days to renewal, with auto-renew, notice days and annual value | 84 contracts; 15 renew within 90 days |
| vendor_spend_report.xlsx | 24 months of forecast and actual per contract; monthly totals; totals by category | May 2026: $223,693 against $216,532 |
| utilization_report.xlsx | Seats bought and used, unused seats and their yearly cost, lowest use first | $150,048 a year of unused seats |

## How the alerts are rated

| Severity | Renewal | Spend over forecast, last month | Seat use, last month |
| --- | --- | --- | --- |
| CRITICAL | 0 to 7 days | More than 30% | Under 30% |
| HIGH | 8 to 30 days | More than 20%, up to 30% | 30% to under 50% |
| MEDIUM | 31 to 60 days | More than 10%, up to 20% | 50% to under 70% |
| LOW | 61 to 90 days | More than 5%, up to 10% | 70% to under 80% |

A contract can carry up to three alerts, one of each type. On the sample, 77 alerts fall on 55 of the 84 contracts.

## How to review

Work in this order.

1. **Check the run.** All tests pass and `make validate` says PASSED. If the load stops on an auto-renew value, correct the register; the agent does not guess.
2. **Auto-renew locked.** Filter `alerts_report.xlsx` for auto_renew_risk = Yes. These contracts renew by themselves and their notice date has passed; only the vendor can agree to a change. On the sample there are four, $124,740 a year.
3. **Notice dates still open.** For every auto-renewing contract in `renewal_calendar.xlsx`, subtract notice_days from renewal_date. Any notice date in the next 30 days needs a decision now. The agent does not show this date yet. On the sample, Zoho CRM's notice date is Jun 6.
4. **Critical and high renewals.** Confirm with each owner whether to renew, resize or end the contract, and note the decision.
5. **Spend alerts.** Look at the dollar amount, not just the percent: on the sample, the 31 spend alerts are $7,087 over in May together. Ask owners about the largest.
6. **Unused seats.** Sort `utilization_report.xlsx` by annual waste. Seats are usually cut at renewal, so pair this list with the renewal calendar.
7. **Record what was decided** outside the agent, and any silenced alert in AUDIT.md with an approver and an expiry.

## What each alert asks you to do

| Alert | What to do |
| --- | --- |
| RENEWAL, auto-renew locked | Ask the vendor for any change you need; otherwise plan for the renewal on current terms |
| RENEWAL, auto-renew not locked | Decide before the notice date: renew, renegotiate seats or price, or give notice through Legal |
| RENEWAL, no auto-renew | The contract ends on its renewal date unless renewed; decide in time to avoid a gap in service |
| SPEND_VARIANCE | Ask the owner why; check for usage charges, overages or a price change; update the forecast if the change will last |
| UTILIZATION | Confirm the seats needed with the owner; reclaim unused seats now where the contract allows, or cut them at renewal |

## Setting it up for a new client

1. Map the client's contract register to the `Contracts` sheet, one row per contract, with notice days and auto-renew taken from the contract itself.
2. Tie the spend feed to the ledger for the last 24 months, or as many as exist; flag any vendor paid with no contract in the register.
3. Export active seats from each per-seat tool's admin console. For large flat-fee contracts, agree another usage measure.
4. Set the reference date to the run date and confirm the thresholds with the CFO (both are in the code today; see the controls memo).
5. Run a past month as a test and compare the renewal list with procurement's own before going live.

## Limits

- It does not renew, cancel or change any contract, send a notice or contact anyone.
- It alerts on renewal dates; notice dates must be worked out by hand for now.
- It sees seat use only on per-seat contracts; flat-fee contracts always read as fully used.
- Spend alerts look at one month only, by percent, with no dollar floor.
- The six-month forecast is a straight-line trend; its low and high cases are a fixed 8% either side.
- It runs as of Jun 1, 2026 and uses the thresholds written in the code until configuration is wired in.
- Its inputs are trusted as given; nothing ties them to the ledger.

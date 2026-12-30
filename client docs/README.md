# Client docs

Six pieces for taking the software renewal alert agent to a client, a CFO or a board. Each comes as a PDF to send; the memos and the guide also have a Markdown copy that reads on GitHub, and the two decks come as editable PowerPoint in Arial.

| # | Document | For | Files |
|---|---|---|---|
| 1 | Executive memo | A CFO: what renews in the next 90 days, the auto-renewals already locked, spend against forecast, unused seats, and the decisions needed | [Markdown](01-executive-memo.md) · [PDF](01-executive-memo.pdf) |
| 2 | Controls and risk memo | The Controller, procurement, IT and internal audit: where the agent sits, control matrix, segregation of duties, data handling, AI risks, gaps to close before a pilot | [Markdown](02-controls-and-risk-memo.md) · [PDF](02-controls-and-risk-memo.pdf) |
| 3 | Board presentation, 9 slides | A board: summary, renewal calendar, the next 30 days, spend, spend alerts, unused seats, outlook and blind spots, decisions | [PowerPoint](03-board-presentation.pptx) · [PDF](03-board-presentation.pdf) |
| 4 | Renewal dashboard, 2 pages | A one-glance view: headline figures, the 15 renewals with notice dates, value by window, alerts by type and severity, monthly spend, spend alerts, unused seats, seat use and the outlook | [PDF](04-renewal-dashboard.pdf) |
| 5 | Client pitch deck, 11 slides | A first meeting with a prospective client: problem, what the agent checks and finds, why the notice date matters, how it works, controls, what is fixed first, a 4-week pilot and pass marks | [PowerPoint](05-client-pitch-deck.pptx) · [PDF](05-client-pitch-deck.pdf) |
| 6 | Overview and instructions | The finance or procurement team that runs it each month: inputs, commands, outputs, how alerts are rated, how to review and limits | [Markdown](06-overview-and-instructions.md) · [PDF](06-overview-and-instructions.pdf) |

Documents 1, 3 and 4 are written as if for the fictional FlowSync, as of the agent's reference date of Jun 1, 2026, with spend and seat data to May 2026. Every figure comes from a fresh run of the agent's own modules on the committed sample workbook ([`data/software_contracts.xlsx`](../data/software_contracts.xlsx)): 68 tests passed, and the four workbooks the run wrote match the ones in [`outputs/`](../outputs/) cell for cell. A few figures are read straight from the same workbook rather than from an agent output, and say so where they appear: notice dates (renewal date less notice days), the CRM and office suite groupings, seat counts for contracts outside the top ten, and the flat-fee contract total.

The interactive dashboard ([`dashboard/index.html`](../dashboard/index.html)) and the HTML board deck ([`docs/executive_deck.html`](../docs/executive_deck.html)) stay as they are; their alert, renewal, spend, waste and forecast figures agree with this folder.

## Differences found and how these documents handle them

| Where | What the repository says | What the run or the data shows | What these documents do |
|---|---|---|---|
| README badge, Testing and layout; INSTRUCTIONS.md; CLAUDE.md; AUDIT.md checklist | 42 tests | 68 tests in 7 suites, all passing | Use 68 |
| README Key Metrics | 84 software vendors tracked | 84 contracts with 78 distinct vendors (Salesforce, HubSpot and Datadog have three contracts each) | Say 84 contracts with 78 vendors |
| README, dashboard and HTML deck | About $2.46M of annual SaaS spend | $2,460,588 is the register's annual contract value; actual spend over the last 12 months was $2,637,148, 7.2% more | Call $2.46M annual contract value and raise the gap as a question for finance |
| README, dashboard and HTML deck | Average utilization 83% (83.5%) | That average includes the 36 flat-fee contracts, which the register records as one seat, always used; the 48 per-seat contracts average 71.1%. The "44 contracts over 90%" also includes all 36 flat-fee contracts | Give no portfolio average; show seat use by band and say what the flat-fee contracts hide |
| HTML deck, spend slide | "2024 Annual $2.53M run-rate" | Could not be tied: the first 12 months of actual spend are $2.56M and December 2024 annualised is $2.58M | Not used |
| Dashboard and HTML deck | P10, P50 and P90 forecast bands | The low and high cases are the base case less and plus a fixed 8% | Call them low, base and high cases and say the range is fixed |
| `skills/alerting.md` | Alerts de-duplicated by contract | 20 contracts carry two or three alerts | Count 77 alerts on 55 contracts; listed as gap 8 in the controls memo |
| HUMAN_IN_THE_LOOP.md | A silencing list in `alerter.py` | No such list exists; nothing can be silenced | Listed as gap 9 in the controls memo |
| INSTRUCTIONS.md | RENEWAL_ environment variables set paths, reference date and forecast months | `config.py` reads them, but no module uses `config.py`; thresholds and the Jun 1, 2026 date are fixed in the code | Listed as gap 2 in the controls memo |
| `make data` | Reproducible with seed 42 | Rebuilding the workbook changes one cell in the Vendor_Summary sheet by a cent (Confluence average monthly actual, $396.07 against $396.08 committed); the agent does not read that sheet | Use the committed workbook |

Targets and names in [brackets] in the controls memo, the board deck's later decision dates and the pitch deck are placeholders to fill in per client.

The decks were checked in LibreOffice, which rendered the PDFs; they have not been opened in Microsoft PowerPoint.

Nothing here is legal or procurement advice. The company, its vendors, contract owners and prices are made up, and no firm or vendor has reviewed or endorsed these documents.

# Executive Memo: Software Renewals, Spend and Unused Seats at Jun 1, 2026

Dec 30, 2026 · Kamil Kolacek

**To:** Chief Financial Officer, FlowSync
**From:** Kamil Kolacek
**Re:** SaaS portfolio review at Jun 1, 2026: what renews next, what is over budget, what is unused, and the decisions needed

*Illustrative memo. FlowSync, its vendors, contract owners and every figure below come from the synthetic sample data in this repository, as the agent's run for Jun 1, 2026 reports them. Nothing here is legal or procurement advice.*

FlowSync holds 84 software contracts with 78 vendors, worth $2,460,588 a year. Fifteen of them renew in the next 90 days, carrying $500,880 a year, and seven renew within 30 days ($161,940). Four of those seven renew by themselves and are already past their notice date, so they roll over on current terms unless the vendor agrees otherwise: Salesforce Sales Cloud and Marketing Cloud, HubSpot Sales Hub Pro and Service Hub, $124,740 a year together. The urgent decisions are the three Salesforce contracts that renew between Jun 4 and Jun 8. Spend is slightly over plan: May came in $7,162 (3.3%) above forecast, and January to May $29,000 (2.7%) above. Across the portfolio, 506 paid seats were unused in May, which is $150,048 a year at the contracted seat price; the largest single item is Salesforce Sales Cloud, with 20 of 45 seats in use.

## What renews in the next 90 days

| Window | Contracts | Annual value | Renew by themselves |
| --- | --- | --- | --- |
| 0 to 7 days (CRITICAL) | 3 | $118,500 | 2 |
| 8 to 30 days (HIGH) | 4 | $43,440 | 2 |
| 31 to 60 days (MEDIUM) | 4 | $162,240 | 2 |
| 61 to 90 days (LOW) | 4 | $176,700 | 1 |
| **Next 90 days** | **15** | **$500,880** | **7** |

The seven contracts renewing within 30 days:

| Contract | Renews | Annual value | Renews by itself | Notice, days | Seats used | Where it stands |
| --- | --- | --- | --- | --- | --- | --- |
| Salesforce Sales Cloud | Jun 4 | $51,300 | Yes | 30 | 20 of 45 | Notice date passed May 5; renews at 45 seats |
| Salesforce Service Cloud | Jun 6 | $19,200 | No | 30 | 15 of 20 | Ends unless renewed |
| Salesforce Marketing Cloud | Jun 8 | $48,000 | Yes | 14 | Flat fee | Notice date passed May 25 |
| HubSpot Sales Hub Pro | Jun 13 | $19,440 | Yes | 30 | 15 of 18 | Notice date passed May 14 |
| HubSpot Marketing Hub Pro | Jun 19 | $10,800 | No | 30 | Flat fee | Ends unless renewed |
| HubSpot Service Hub | Jun 26 | $6,000 | Yes | 30 | 4 of 10 | Notice date passed May 27 |
| Pipedrive Sales CRM Advanced | Jun 30 | $7,200 | No | 14 | 11 of 12 | Ends unless renewed |

- **The agent ranks by renewal date; the real deadline is the notice date.** All four locked contracts sat in the agent's 90-day window while their notice dates were still open, but an alert only says "auto-renew locked" once the notice date has passed. The next notice date that can still be met is Zoho CRM Enterprise (auto-renews Jul 6, notice by Jun 6, $3,840).
- **Two locked contracts are also under half used.** Salesforce Sales Cloud (20 of 45 seats, $28,500 a year unused) and HubSpot Service Hub (4 of 10 seats, $3,600) roll over at their current seat counts unless the vendors agree to a change.
- **Four CRM tools renew within 35 days.** Salesforce Sales Cloud, HubSpot Sales Hub Pro, Pipedrive and Zoho CRM cost $81,780 a year together, and 52 of their 83 seats are in use. This is the moment to ask whether FlowSync needs all four.
- **Engineering tooling dominates the rest of the window.** Datadog's three contracts renew Jul 13 to Jul 29 ($158,400), New Relic on Aug 12 ($21,600) and Splunk on Aug 20 ($144,000). Datadog Infrastructure's notice date is Jun 13.

## Spend against forecast

| Period | Forecast | Actual | Over (under) |
| --- | --- | --- | --- |
| May 2026 | $216,532 | $223,693 | $7,162 (3.3%) |
| Jan to May 2026 | $1,079,378 | $1,108,377 | $29,000 (2.7%) |
| Jun 2025 to May 2026 | $2,568,854 | $2,637,148 | $68,294 (2.7%) |

- **The percentages are high on small contracts.** In May, 49 of 84 contracts ran above forecast and 31 by more than 5%, which fires a spend alert. Together those 31 were $7,087 over. The two critical ones are Figma Organization (+43.0%, $1,698 against $1,188) and Snyk Team (+35.3%, $893 against $660); the largest high alert in dollars is Intercom Support ($3,690 against $2,957, +24.8%).
- **Actual spend runs above contract value.** The last 12 months of actual spend, $2.64M, is $176,560 (7.2%) more than the register's annual contract value of $2.46M. Usage charges, overages or price increases outside the register would explain it; finance should find out which before the FY2027 software budget is set.

## Unused seats

| Contract | Seats used | Utilization | Unused, per year |
| --- | --- | --- | --- |
| Salesforce Sales Cloud | 20 of 45 | 44% | $28,500 |
| Gong Platform | 12 of 22 | 55% | $10,800 |
| Zendesk Suite Growth | 6 of 15 | 40% | $9,612 |
| Microsoft 365 Business Premium | 43 of 72 | 60% | $7,656 |
| Google Workspace Business Plus | 38 of 72 | 53% | $7,344 |
| **Top 5** | | | **$63,912** |
| **All 47 contracts with unused seats** | **506 seats unused** | | **$150,048** |

- **Unused seats are a renewal saving, not a refund.** Most seats are paid for the term, so the $150,048 is recovered only by cutting seat counts at each renewal. The utilization alerts cover the 31 contracts under 80% use ($129,498); the other $20,549 sits on contracts above 80%.
- **FlowSync pays for two office suites.** Microsoft 365 and Google Workspace are both bought for 72 people, $34,560 a year together, and both are about half used.
- **The agent cannot see most of the money.** Seat counts exist for 48 per-seat contracts worth $482,748. The other 36 are flat-fee contracts worth $1,977,840 (80% of the portfolio), including SAP, AWS, Workday and Snowflake. The register records them as one seat, always fully used, so no amount of unused capacity there would show.

## Outlook

The agent projects June to November 2026 spend at $1,354,825 (base case), from each contract's trend over the last six months. The low and high cases, $1,246,439 and $1,463,211, are the base case less and plus a fixed 8%; they are a range for discussion, not a statistical interval.

## Decisions needed

1. **Salesforce, by Jun 3.** Decide whether to renew Service Cloud (ends Jun 6 unless renewed). Ask Salesforce to reduce Sales Cloud from 45 seats to a number close to the 20 in use at its Jun 4 renewal, accepting that the notice date has passed and the vendor may decline. Confirm that Marketing Cloud (Jun 8) is still wanted.
2. **The CRM question, by Jun 6.** Decide whether FlowSync keeps four CRM tools. Zoho CRM's notice date is Jun 6; HubSpot Marketing Hub Pro (Jun 19) and Pipedrive (Jun 30) end unless renewed.
3. **Datadog and observability, by Jun 13.** Open the Datadog negotiation before the Infrastructure notice date, and decide whether New Relic (Aug 12) is still needed alongside Datadog.
4. **Seats.** Ask each contract owner to confirm the seat count they need before their renewal, starting with the five contracts in the table above.
5. **Spend.** Ask the owners of Figma, Snyk and Intercom why May ran over, and have finance explain the gap between actual spend and contract value.
6. **Going forward.** Alert on notice dates rather than renewal dates, so no auto-renewal is missed again, and collect usage data for the large flat-fee contracts.

## How this was produced

The open-source software renewal alert agent evaluated every contract in the register, with 24 months of spend and seat data (Jun 2024 to May 2026), against its renewal, spend and utilization thresholds as of Jun 1, 2026. Python does all of the arithmetic; no AI model is in the calculation. Figures come from a fresh run of the agent on the sample workbook, and match the four workbooks in `outputs/`. Notice dates, the CRM and office suite groupings and the flat-fee totals are read from the same register. The agent changes no contract and contacts no one.

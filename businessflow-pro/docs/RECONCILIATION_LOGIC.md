# From a payout report to a reviewed difference

A customer payment records money received against an invoice. A settlement records the net deposit reported by the bank, courier or marketplace. The two can occur on different days. Each delivered order creates one expectation. External order reports can create expectations without adding sales or inventory movements.

**Expected net** = gross eligible order value − approved return credits − agreed commission − authorized fees − other deductions.

**Difference** = expected net − actual net. Enter net bank amounts in amount. Reported commission, fees, tax and delivery deductions are evidence for comparison. They are never subtracted a second time. Positive differences may need investigation. Negative differences are overpayments or unmatched deposits. A recovery entry documents the investigation and does not create cash or alter the original bank amount.

```mermaid
flowchart TD
 A[CSV or XLSX] --> B[Validate mapped rows and file digest]
 B --> C{Confirm valid rows?}
 C -->|No| D[Roll back preview]
 C -->|Yes| E[Persist net payouts]
 E --> F{Unique exact reference?}
 F -->|Ambiguous or duplicate| G[Hold for review]
 G --> H[Manual split or allocation]
 F -->|Yes| I[Sum linked deposits]
 H --> I
 I --> J{Within terms and tolerance?}
 J -->|Yes| K[Matched]
 J -->|No| L[Review and document outcome]
 L --> M[Resolve or reopen]
```

## Demonstration with the supplied files

Use an empty company and leave Use date range unchecked. The fixture dates are January 2025. Import example_expected.xlsx as Expected order report and example_bank.csv as Bank. The sample data use fictional references.

| Reference | Expected | Actual | Under review | Explanation |
| --- | ---: | ---: | ---: | --- |
| DEMO-COD | ₹40,000 | ₹0 | ₹40,000 | Missing COD settlement |
| DEMO-B | ₹6,00,000 | ₹5,75,000 | ₹25,000 | Fee exceeds approved amount |
| DEMO-C | ₹3,60,000 | ₹3,45,000 | ₹15,000 | Short payment |
| Total | ₹10,00,000 | ₹9,20,000 | ₹80,000 | No loss confirmed |

Open DEMO-COD. Assign an investigator, select Investigating and add a note. Enter 10000 in New recovery after verifying evidence. At risk becomes ₹70,000. The original difference stays ₹80,000. Case notes opens the case, including attachments and recoveries. To reopen, choose All on the leakage screen, select the row and set Reopened. Record the cumulative confirmed loss and only incremental recoveries. Do not also count a recovered amount as a second new settlement without reviewing the case.

## Matching rules and limits

- Match exact order, invoice, payment or transaction identifiers. A repeated transaction reference is flagged. A duplicate settlement ID is rejected by the database. Explicit splits take precedence. Multiple installments with distinct transaction IDs can match one order.
- Use Match manually to distribute one payout across several expectations. Allocations replace that payout's previous distribution and must sum exactly to its net amount. Audit records keep the submitted splits. Grouped fee terms need human review.
- Unlinked payouts may show up to five amount and date suggestions. Suggestions never post themselves. Dates are ISO calendar days. Defaults are five days and zero amount tolerance. Adjust them in Company settings. The comparison uses the expectation date and settlement date.
- At risk sums positive open differences after recoveries and losses. It includes pending settlements. Unmatched credits do not cancel unrelated shortfalls. The match rate is the share of evaluated rows classified Matched. It is a workflow statistic. Recovery rate uses recovered divided by recovered plus risk plus recorded loss, with a denominator floor of one currency unit.
- Cases and manual decisions persist. The comparison itself is recalculated from live records. A report is a point-in-time export. Historical reconciliations are not versioned snapshots. Confirmed losses do not create general-ledger write-offs.

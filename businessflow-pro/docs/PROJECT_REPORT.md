# BusinessFlow Pro project report

**One Platform. Complete Business Control.**

## Abstract

A small retailer can invoice a customer, accept a payment and still receive less money than expected from a courier or payment platform. These are separate events with different evidence. BusinessFlow Pro links them to inventory, delivery, expense and investigation records. The demonstration uses fictional Indian businesses, INR pricing and dates interpreted in the company timezone. It can run locally without a language model or payment subscription.

## Problem and scope

Consider a distributor with bank statements, delivery reports and sales spreadsheets. Reference gaps and inconsistent fee bases make reconciliation difficult. A spreadsheet total may appear correct because an unrelated overpayment offsets a missing deposit. The application matches identifiable references, exposes remaining uncertainty and records a human decision. Scope includes CRM, team tasks, purchasing, orders, returns, cash activity, analytics and exports. It excludes statutory filing and live payment execution.

## Architecture and data design

A React workspace talks to a versioned FastAPI service. The service rechecks membership, validates commands and runs related SQLAlchemy operations in one database transaction. Business masters are separated from order lines and payment records. Historical line prices, costs, discounts and tax preserve the original sale. Order and movement history support tracing. A worker consumes mail and report jobs from PostgreSQL. A scheduler handles reminders, recurring drafts and retention of temporary jobs.

## Accounting example

An order contains two units priced at ₹100 with unit cost ₹40. A ₹20 discount reduces taxable product sales to ₹180. A 10% product tax adds ₹18 and shipping adds ₹12. The invoice totals ₹210. On delivery, ₹192 is recognized as revenue including shipping and excluding sales tax. COGS is ₹80, giving ₹112 profit before other costs. Payment affects collections and outstanding balance. One resellable return credits ₹99 and reverses ₹40 COGS. The remaining profit is ₹62. A damaged return does not reverse cost.

The ledger is a management posting register. Gross product sales less returns and discounts gives net product sales. The implementation adds separately posted shipping revenue before deducting historical cost. Approved operating expenses reduce operating profit. Other income increases net profit. Other expenses and entered income taxes reduce it. Inventory receipt and supplier payment do not automatically create operating expenses. Do not enter the same inventory purchase as a separate operating expense. Stock valuation uses current standard cost, without lot-level FIFO. Tax uses a configured product percentage and an order-level split between CGST plus SGST or IGST. Shipping is untaxed in this example. Credits exclude shipping. Consult a qualified accountant for applicable rules before commercial use.

## Verification and limitations

The test design includes isolated companies, concurrent attempts for limited stock, refusal of excessive returns, file replay and an end-to-end comparison with known synthetic amounts. TEST_REPORT.md records the measured counts and environment. The results demonstrate engineering behavior on controlled data. They cannot establish customer savings, legal compliance, forecasting accuracy in a live shop or guaranteed uptime.

## Next steps

Prioritize production security review, provider-specific sandbox tests, migrations frozen independently of model definitions, reconciliation snapshots, audited double-entry accounting, bulk-import queues and a longer evaluation across external trading periods. See the linked user manual, deployment guide and status register for operating details.

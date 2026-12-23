# Feature status and continuation point

Updated 16 December 2026. “Implemented and tested” means at least the stated path was exercised. It does not imply exhaustive coverage of all inputs, browsers or failure conditions.

| Area | Status | Evidence or outstanding work |
| --- | --- | --- |
| Architecture, schema, migrations, database and seed | Implemented and tested | Empty PostgreSQL installation, rerun, role accounts and both small and large data paths |
| Registration, sign-in, logout, recovery, password change, expiration and OTP | Implemented and tested | API and browser tests, token redemption and role invitations. Development tests inspect queued links |
| Membership, switching, authorization, isolation | Implemented and tested | Cross-company records, file denial, scoped keys and employee restrictions. Roles use a fixed permission matrix |
| Dashboard, filters, search, admin navigation, theme and mobile employee view | Implemented and tested | Chromium walkthrough plus component tests |
| Customer records, leads and assigned tasks | Implemented and tested | Edit, archive, conversion and employee status changes |
| Employee directory, departments, comments, vendor administration | Partially implemented | Profile CRUD, notes and assignment exist. Department labels are free text. Supplier performance is limited to delayed receipts |
| Order, inventory, reservation, transfer, purchasing, cancellation and returns | Implemented and tested | Includes concurrency, rollback, partial receipt, damaged returns and credit caps |
| Invoices, ledger, receipts, drafts, expenses and refunds | Implemented and tested | Invoice PDF, accounting examples and separate cash collection. Management postings only |
| Advanced accounting and tax | Partially implemented | Basic Indian tax grouping and standard-cost inventory. No statutory certification, double-entry journal, filing, lot-cost engine or period closing |
| Settlement matching and investigation | Implemented and tested | Exact and partial receipts, batch allocation, manual review, terms, recovery, notes and known risk example. Live recomputation only |
| Imports | Partially implemented | CSV and XLSX mapping, preview, transactional successful rows, file replay detection, error reports. Synchronous up to 5,000 rows, no full batch undo after commit |
| Rule alerts, Isolation Forest and demand models | Partially implemented | Scoring and holdout evaluation run. No independent labeled performance study, promotion features, uncertainty intervals or model registry |
| Flow AI built-in queries | Implemented and tested | Role-based query denial and provider failure fallback. Keyword routing with limited intents |
| Local and external model summaries | Requires external configuration | Supply approved model and endpoint and validate data handling |
| Reports | Implemented and tested | 23 report types × 3 formats opened in tests. Private queued XLSX job verified. Layouts are generic and do not embed charts |
| Notifications and scheduler | Partially implemented | Private alerts, read states, recurring drafts and digest preferences. Alert list is selective. Complete overdue emailing, long-running retries and schedule behavior need additional verification |
| SMTP and live delivery | Requires external configuration | Mailpit Compose configuration included. No successful real mail delivery tested |
| Profile images, company logo, optional settings and deactivation | Implemented but unverified | Main routes exist. Complete browser journeys remain untested |
| API keys, event signatures and audit | Implemented and tested | Scope, revocation, HMAC verification, event replay, audit reads and exports. Some administrative changes have summary audit entries only |
| Razorpay, Stripe, Shopify, WooCommerce, Google Sheets, ERP and CRM live adapters | Not implemented | File exchange and generic read-only REST and signed event intake are available. No live sync or payment initiation |
| Customer retention cohorts, predictive lifetime value and full BI integration | Not implemented | Basic customer spend, repeat rate, product rankings and sanitized aggregate export are available |
| Docker Compose, Nginx, Windows launchers, CI and daily backup scheduling | Implemented but unverified | Configuration included. No Docker daemon, Windows shell or hosted CI runner used |
| Native PostgreSQL backup and restore | Implemented and tested | Isolated restore with counts and totals checked |
| Hosted production service, independent compliance audit, object storage and high availability | Not implemented | Private local project only. Deployment guide lists prerequisites |
| Documentation and portfolio material | Implemented and tested | ZIP inventory, local links, generated OpenAPI, database diagrams, demo script and 55 questions |

## Development record

1. Designed the data model, tenant boundary and identity services.
2. Built transactional commands and read models for master records, sales, inventory, procurement and finance.
3. Added payout allocation, investigation, workbook automation, reports and model services.
4. Built the React workspace and linked the components to the API.
5. Verified database, browser and export behavior. Added private export jobs, worker health, sample files and high-volume seed generation.
6. Packaged operational guides, CI, configuration, portfolio material and reproducible tests.

## Continue here

First validate Compose on a clean Docker host and all four maintenance launchers on Windows. Verify Mailpit delivery, retries, scheduler behavior, image uploads and restoration with encrypted secrets. Follow with provider-specific sandbox adapters when approved, durable versioned reconciliation snapshots, asynchronous large imports and further performance work. Independently review accounting, database privileges, tenant isolation, logs, dependencies, privacy and backups before accepting real client data.

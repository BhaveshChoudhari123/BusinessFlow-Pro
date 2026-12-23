# BusinessFlow Pro verification report

**16 December 2026 · Private synthetic data · Development build**

## Results

| Check | Result | Scope |
| --- | --- | --- |
| Pytest and FastAPI TestClient | 149 passed, 0 failed | Isolated PostgreSQL database with migrations. 23.13 seconds in the recorded clean run |
| Vitest and Testing Library | 6 passed, 0 failed | Formatting, role rules, empty and loading states, escaping and invoice minor-unit calculation |
| Playwright | 5 passed, 0 failed | Real Chromium, Vite, FastAPI and PostgreSQL. 24.0 seconds in the recorded run |
| Total automated tests | **160 passed, 0 failed** | Does not count earlier runs, manual inspection or benchmarks |
| Dependency installation | Passed | Fresh virtual environment, 59 Python packages checked for compatibility, npm ci from package-lock |
| TypeScript and production bundle | Passed | Type checking and Vite build completed |
| Fresh database and repeat seed | Passed | Alembic upgrade, explicit small seed and second seed preserving credentials and rows |
| Native backup and restore | Passed | pg_dump and pg_restore into another database with counts and amount sums compared |
| Persistence | Passed | Restarted Uvicorn and signed in through the Vite proxy. The primary demo company retained 145 orders |
| ZIP extraction | Passed | Installed the source tree from an extracted archive. Inspected the package for credentials, databases and build folders |

Debian 13 x86-64, CPython 3.12.16, PostgreSQL 16.2 local TCP, Node 24.24.0, npm 11.21.3, Playwright 1.57, headless Chromium 143 and one browser worker. The PostgreSQL distribution and Chromium executable were test tools installed outside the project. No production data or credentials were used. An intermediate SQLite run also passed 145 tests before the last additions. The final reference suite used PostgreSQL.

## Coverage

The backend suite includes 69 format cases. It downloads each of 23 report types as CSV, XLSX and PDF, parses CSV, reopens workbook sheets with OpenPyXL and extracts PDF text with pypdf. The tests check document structure and company labels when present. They do not validate the layout or every figure of each report.

Other checks include password, OTP and reset tokens, membership switching, employee ownership, accountant and manager permissions, scoped and revoked API keys, signed webhook replay, cross-company attachments, sessions, stock commands, concurrent reservations, multiple products, rollback, deliveries, cancellations, returns, refunds, historical prices, supplier receipts, expenses, idempotency, discrepancy matching and allocations, import replay, forecast fallback, anomaly alerts, offline AI and export privacy.

### Browser scenarios

1. Create an empty workspace, customer, product and order. Advance to delivery, open an invoice, check the payment amount, record payment, reload and verify dashboard revenue.
2. Sign in as admin. Check the donut, dark theme persistence, calendar filter, workspace search, pagination, empty search and every visible admin navigation destination. Collect uncaught page errors, console errors and failed HTTP responses.
3. Sign in as an employee at 390 × 844. Verify the restricted menu, page width and assigned task.
4. Abort the initial session request and verify successful recovery through Try again.
5. Import both example settlement files, verify ₹80,000 at risk, record a ₹10,000 recovery and confirm ₹70,000 remaining with case notes.

### Known calculation checks

- Two ₹100 items, ₹20 discount, 10% tax, ₹12 shipping and ₹40 unit cost produce ₹210 billed and ₹112 profit before expenses. Collection does not duplicate revenue.
- The partial resellable return credits ₹99 and leaves ₹62 profit. A damaged return leaves ₹22. An excess refund fails.
- Expected settlements of ₹10,00,000 less ₹9,20,000 in linked deposits leave ₹80,000 under review. The machine-readable example covers missing COD, unauthorized fees and a short payout.
- Two simultaneous orders against two available units yielded one accepted order and one conflict. The second line of an invalid multi-item order rolled back the first reservation.
- A separate native PostgreSQL restart and dump exercise retained 169 orders totaling ₹7,96,346.60 across three lightweight demo companies before restart, after restart and after isolated restoration.

## Performance observations

These are local observations, with no concurrent user load or network latency simulation. They do not establish service guarantees.

| Measurement | Observed result |
| --- | --- |
| Sign-in click to visible recent orders | 986 ms for admin, 996 ms for employee in one clean run |
| Lightweight PostgreSQL TestClient, six calls per endpoint in a development run | Median orders 14.15 ms, customers 13.7 ms, inventory 16.95 ms, reconciliation 32.4 ms, forecasting 40.9 ms and dashboard 57.9 ms |
| Large seed creation | 24.396 seconds in one local run, 198,562 stored rows including history and line records |
| Large seed population | 3 companies, 20 accounts, 2,030 customers, 512 products, 56 suppliers, 10,024 orders, 20,048 payment attempts and 2,012 expenses |
| Large dashboard service, main company, 17 November–16 December 2026 | 926.5, 703.6 and 679.5 ms after query changes. This excludes HTTP and rendering. The 500 ms target was missed for this calculation |
| Large consistency check | Zero differences across six checks covering stock vs bins, movements, line totals, collections, sales postings and invoice balances |

The large generator imports historical delivered orders in batches. It does not simulate 10,000 simultaneous HTTP clients. Match evaluation still loads company data. Further tuning should include paginated reconciliation, precomputed aggregates and measured cache invalidation.

## Reproduction

Use a disposable PostgreSQL database with TEST_DATABASE_URL and a separate disposable application database with DATABASE_URL. Run from backend after installing the locked requirements.

```sh
alembic upgrade head
python -m pytest -q --tb=short
python -m app.seed small
python -m app.seed small
python -m uvicorn app.main:app --no-access-log
```

Use these commands in the extracted frontend.

```sh
npm ci
npm run build
npm test
npx playwright install chromium
npm run dev -- --host 127.0.0.1
```

In another frontend terminal run `npm run e2e`. Use CHROMIUM_PATH for an existing Chromium executable. Tests expect the generated small demo-access.txt file in the backend folder. For a native PostgreSQL backup set PGDATABASE and other connection variables, then run the two scripts in docs/BACKUP_AND_RESTORE.md. To recreate the large benchmark, seed large in a separate empty development database. The seed refuses to overwrite existing demonstration accounts.

## Defects found and corrections

- A nonexistent font stylesheet path blocked Vite. Switched to the installed font entrypoint.
- A numeric forecast option failed while constructing a validation message. Converted options to text.
- Decimal strings prevented donut slices from rendering. Converted chart values to numbers only for visualization. Money calculations remain on the server.
- A quick route change could open payment from an order with a zero initial value. Added its linked invoice balance as a fallback. The browser test targets the invoice cell and asserts the prefilled amount.
- Two test helpers mishandled negative expected profit and authenticator codes. Corrected both and reran the suites.
- The first restart probe inherited an unrelated SOCKS proxy. A local-only probe with a clean environment resolved the harness failure. No proxy setting is required in the application.

## Outstanding checks

No Docker daemon, Windows execution, successful SMTP delivery, hosted GitHub workflow, remote payment adapter, production-scale load test, external AI call or independent security assessment was exercised. A Starlette TestClient deprecation warning for httpx and build-time dependency directive warnings remain. UI coverage samples workflows. It does not exhaust every form, dialog, browser or accessibility combination. See PROGRESS.md for feature-specific limitations.

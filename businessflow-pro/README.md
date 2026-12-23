# BusinessFlow Pro

<img src="frontend/public/mark.svg" alt="BusinessFlow mark" width="48">

**One Platform. Complete Business Control.**

A small distributor ships an order, records the customer's payment and receives a smaller payout. Where did the difference go? BusinessFlow links the order, stock movements, invoice, payment and settlement review in one company workspace. It tracks amounts still under review separately from recoveries and confirmed losses.

![BusinessFlow demo dashboard](docs/dashboard.png)

## Start locally

Use a current Docker Desktop installation with the Compose v2 plugin and Linux containers. Extract the entire archive first. Open a terminal inside the folder containing this README.

```sh
docker compose up --build -d
docker compose ps
```

Windows users can double-click **START_WINDOWS.bat**. Open [BusinessFlow](http://localhost:8080), [API docs](http://localhost:8080/docs) or [local mail](http://localhost:8025). Choose **Create account** for an empty company. Verify the email in the local inbox before inviting teammates.

### Explore the synthetic companies

Run **DEMO_WINDOWS.bat** after startup, or run both commands below. Use one of the generated email and password pairs on the sign-in screen. Leave the authenticator field empty unless you enrolled it. Keep the terminal private.

```sh
docker compose exec -T backend python entry.py python -m app.seed small
docker compose exec -T backend cat /demo/demo-access.txt
```

To pause, run `docker compose stop` or open **STOP_WINDOWS.bat**. To resume, run `docker compose start`. Keep the persistent volumes. Review [installation](docs/INSTALLATION.md) for the manual Python and Node path tested on Linux, including the lightweight SQLite option. Docker and Windows execution require separate validation.

## Try the ₹80,000 investigation

Create an empty workspace via your profile. In **Import center**, select **Expected order report**, upload `sample_data/excel/example_expected.xlsx`, preview and import. Select **Bank**, upload `sample_data/csv/example_bank.csv` and repeat. Open **Revenue leakage** with all dates. The example has ₹10,00,000 expected, ₹9,20,000 received and no confirmed loss. [Follow the investigation](docs/RECONCILIATION_LOGIC.md).

## Inside the repository

| Directory | Contents |
| --- | --- |
| frontend | React, TypeScript, Vite, Tailwind, local Radix UI components, Lucide, TanStack Query and Table, Recharts, React Router, React Hook Form, Zod and Framer Motion |
| backend | FastAPI, Pydantic, SQLAlchemy Core, Alembic, PostgreSQL, optional SQLite, durable outbox, report jobs, NumPy and scikit-learn |
| infrastructure and scripts | Nginx proxy, database initialization, backups and isolated restoration |
| sample_data | Synthetic CSV and XLSX inputs for each supported source |
| docs | Setup, data dictionary, diagrams, testing, demo, portfolio and interview material |

```mermaid
flowchart TD
 Browser[React workspace] --> Proxy[Nginx]
 Proxy --> API[FastAPI]
 API --> Access[Session and membership]
 Access --> Logic[Business commands and reporting]
 Logic --> DB[(PostgreSQL)]
 Worker[Mail and report worker] <--> DB
 Scheduler[Schedule and alerts] --> DB
 Worker --> Inbox[Mailpit or SMTP]
 Logic -. optional .-> Models[Ollama or external summarizer]
```

## Verification and scope

Run `python -m pytest -q` inside backend with dependencies installed. Run `npm ci`, `npm run build` and `npm test` inside frontend. For `npm run e2e`, first start a disposable seeded API and Vite, then run `npx playwright install chromium`. Browser tests create synthetic workspaces. See [test evidence](TEST_REPORT.md) and [feature status](PROGRESS.md) before using real data.

- [User guide](docs/USER_GUIDE.md) · [Administration and permissions](docs/ADMIN_GUIDE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Architecture and diagrams](docs/SYSTEM_ARCHITECTURE.md) · [Database and ER diagrams](docs/DATABASE_SCHEMA.md) · [REST API](docs/API_DOCUMENTATION.md) · [OpenAPI JSON](docs/openapi.json)
- [Security](docs/SECURITY.md) · [Environment](docs/ENVIRONMENT_SETUP.md) · [Deployment](docs/DEPLOYMENT.md) · [Backups](docs/BACKUP_AND_RESTORE.md)
- [Business requirements](docs/BUSINESS_REQUIREMENTS.md) · [Software specification](docs/SOFTWARE_REQUIREMENTS_SPECIFICATION.md) · [Project report](docs/PROJECT_REPORT.md) · [Models and Flow AI](docs/AI_AND_ML_DOCUMENTATION.md)
- [Demo](DEMO_SCRIPT.md) · [Portfolio](docs/PORTFOLIO_GUIDE.md) · [Résumé](RESUME_CONTENT.md) · [Interview questions](INTERVIEW_PREPARATION.md) · [Change log](CHANGELOG.md)

### Contributing

Use a disposable database and a branch. Add a migration for data model changes. Test both allowed and denied roles, company boundaries and rollback for each command. Include an example with expected amounts for financial changes. Keep credentials, dumps, uploads and real business data out of commits. Review the remaining work in PROGRESS.md.

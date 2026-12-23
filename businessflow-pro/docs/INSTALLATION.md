# Installation

Extract the folder to a short, writable path such as `C:\Projects\businessflow-pro`. Keep frontend and backend together. Opening index.html directly cannot run the API. Use synthetic records first.

## A. Docker Compose

Install Docker Desktop with WSL 2 and Linux containers on Windows 10/11, Docker Desktop on macOS or Docker Engine with the Compose plugin on Ubuntu. Start Docker. Run from the repository root.

```sh
docker info
docker compose version
docker compose config --quiet
docker compose up --build -d
docker compose ps
docker compose logs --tail=60 backend
```

A one-time init service creates local random secrets and a writable demo directory. The database initialization creates a non-superuser called flow. The API migrates the schema on startup. Check [readiness](http://localhost:8080/health/ready) for a true result. Create an account at [localhost](http://localhost:8080). The local inbox at [Mailpit](http://localhost:8025) catches email, including password recovery. Keep both ports private.

Windows launchers run from their own folder. START checks Docker and local ports, copies missing configuration and waits for readiness. DEMO explicitly creates fictional businesses and shows passwords. STOP preserves volumes. BACKUP writes a dump in backups. RESTORE requires confirmation and always creates a separate database. Do not remove volumes to fix a startup problem.

## B. Manual installation

Install CPython 3.12 with pip and venv, Node.js 24 with npm and, for the primary path, PostgreSQL 16 including command-line tools. On Windows enable the Python launcher and add the PostgreSQL bin folder to PATH. On Ubuntu use a Python 3.12 environment with the venv package. On macOS use native builds for your processor. Confirm versions before installing.

For PostgreSQL, use a database administrator account to create a private login and an empty database. Use the interactive password prompt. On Ubuntu you may need to run these as the postgres OS account.

```sh
createuser --pwprompt flow
createdb --owner=flow businessflow
```

Create a file named `backend/.env`. The literal password placeholder below must be replaced with a URL-encoded local password. Use a private development database. For a quick local SQLite run, omit DATABASE_URL entirely. Only SQLite skips the PostgreSQL installation.

```dotenv
APP_ENV=development
APP_URL=http://localhost:5173
DATABASE_URL=postgresql+psycopg://flow:REPLACE_PASSWORD@127.0.0.1:5432/businessflow
SMTP_HOST=localhost
SMTP_PORT=1025
```

### Terminal 1 on Windows PowerShell

```powershell
Set-Location backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m app.seed small
Get-Content demo-access.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

### Terminal 1 on Ubuntu or macOS

```sh
cd backend
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
alembic upgrade head
python -m app.seed small
cat demo-access.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Skip the seed and credential display commands for a fresh company. The local private key appears in backend/.flow-key when no SECRET_KEY is set. Keep it safe for authenticator users.

### Terminal 2 on all systems

Start from the repository root.

```sh
cd frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Visit [the local app](http://localhost:5173) and [API docs](http://127.0.0.1:8000/docs). Vite forwards API calls. Use the same browser hostname as APP_URL for links.

### Workers and mail

In two additional terminals, open backend and activate the same virtual environment. Run `python -m app.worker` in one and `python -m app.worker schedule` in the other. On Windows use `.\.venv\Scripts\python.exe` if the environment is inactive. Start a local Mailpit binary listening on 1025 and 8025 or point SMTP settings to your own test inbox. Immediate reports, sign-in and the built-in assistant work without an email server. Invitations, verification, reset links and emailed invoices need delivery.

## Dataset sizes

Use only one seed size per fresh development database. The default small set creates three businesses and four accounts. The large option generates at least 10,000 orders and 20,000 payment attempts. Benchmark doubles the main order count. Use `python -m app.seed large` or `python -m app.seed benchmark` in a separate working installation with an empty database and separate DEMO_PATH. Rerunning seed leaves existing demo companies and credentials intact. Never enable synthetic access on a live deployment.

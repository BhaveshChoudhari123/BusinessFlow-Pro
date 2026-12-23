# Troubleshooting

| Symptom | Check | Recovery |
| --- | --- | --- |
| Launcher exits or shows Docker unavailable | Docker Desktop, Linux containers and Compose v2 | Start Docker and run docker info. Keep the window open to inspect logs |
| Page does not advance after sign-in | Browser Network tab for /auth/login and /auth/session | Use the same hostname throughout. Clear only this app's stale cookie. Use the development environment for local HTTP |
| Port already in use | Ports 8080 and 8025 or manual ports 5173 and 8000 | Stop the conflicting process or update WEB_PORT, MAIL_PORT and APP_URL together |
| Backend unhealthy | Check /health/ready and migration logs | Confirm DATABASE_URL, database permissions, available disk and the schema revision. Keep existing volumes |
| SQLAlchemy cannot load the driver | Python environment and URL prefix | Use the locked requirements and postgresql+psycopg. Run python -m uvicorn from backend |
| No demo data | Account and company switcher | Real registrations start empty. Run explicit seed once and sign in with a generated account |
| Lost demo password | DEMO_PATH or local private demo volume | Read the existing file privately or use the development reset email. Reseeding will not reset passwords |
| Mail missing | Outbox worker, SMTP host and recipient | Start Mailpit and worker. Check failed counts. Request a fresh link if the old one expired |
| Report stays queued | Worker health and request size | Start worker, refresh the queue, narrow the date range or use direct CSV |
| Import shows no valid rows | Mapping, ID ownership, header and date formats | Download the template. Use local database IDs and check the error report. Reimport only corrected failures |
| Cannot ship despite stock | Reserved and Main quantities | Review movement history. Move units back from the other bin or cancel unneeded holds |
| Balance remains after payment | Transaction status and invoice | Check Failed attempts and partial payments. Bank settlements alone do not close invoices |
| Forecast says Limited history | Sales days with shipments | Use the historical demo, or wait for more real observations. Do not present sparse forecasts as validated |
| 403, 409 or 429 | Role, active company, duplicate reference or throttle | Refresh stale tabs, use the proper member, inspect the existing record or wait for throttling to expire |
| Optional AI is offline | Model server, endpoint, secrets and policy | Keep AI_PROVIDER=builtin for local answers |

If a reproducible problem remains, record the request ID, role, screen, expected result and actual behavior. Remove sensitive values before sharing logs. Avoid reset commands that remove persistent volumes.

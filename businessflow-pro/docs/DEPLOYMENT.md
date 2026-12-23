# Deployment and monitoring

The included Compose network is intended for private development. No public resources were provisioned. Local development can use the built-in assistant and file exchange without paid APIs. No free cloud allowance or continuous availability is assumed.

```mermaid
flowchart TD
 Browser[Client] --> Edge[Public TLS edge or local proxy]
 Edge --> Web[Static frontend]
 Edge --> API[FastAPI service]
 API --> DB[(Persistent PostgreSQL)]
 Worker[Report and mail worker] --> DB
 Clock[Scheduler] --> DB
 DB --> Dump[Private backup storage]
 Worker --> SMTP[SMTP provider]
```

## Suggested deployment sequence

1. Choose a VM with container support or separate managed application and PostgreSQL services. Budget for an always-running API, worker, scheduler, database, mail, storage and monitoring. Free development and limited hosting trials offer different availability. Evaluate any plan against the vendor's current limits.
2. Build the frontend with npm ci and npm run build. Serve frontend/dist with SPA fallback. Route /api, /docs, /openapi.json and /health to the API on the same origin. If using a CDN, bypass caching for those paths and cookie-bearing traffic.
3. Run the backend with Python 3.12 and the locked dependencies in the backend working directory. Provide a private DATABASE_URL. Migrate once with alembic upgrade head before deploying replicas. Start the API with `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log`. The supplied image entrypoint is specifically for Compose. For independent services use your secret manager and the direct commands.
4. Run one scheduler and at least one worker using the commands in INSTALLATION.md. Bind the domain to a reverse proxy with a certificate and TLS renewal. Set APP_ENV, APP_URL and SECRET_KEY. Keep Mailpit out of a live deployment.
5. Use an authenticated SMTP provider. The application stores files in PostgreSQL. An object-storage adapter, lifecycle policy and signed access checks are required before moving files elsewhere. For managed PostgreSQL, replace the local backup service with provider snapshots and separate restore drills.
6. Validate health, empty registration, role denial, payment posting, an export, a restore and rollback in a staging environment before accepting users. Do not expose the development launcher on the public internet.

### TLS example for a separate edge host

Use certificates you control. This sample assumes the edge shares the host with the private Compose proxy.

```nginx
server {
    listen 443 ssl;
    server_name business.example.org;
    ssl_certificate /etc/tls/fullchain.pem;
    ssl_certificate_key /etc/tls/key.pem;
    client_max_body_size 6m;
    add_header Strict-Transport-Security "max-age=31536000" always;
    location / {
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto https;
        proxy_pass http://127.0.0.1:8080;
    }
}
```

## Operations

Use `docker compose ps` for state, `docker compose logs --tail=100 backend worker scheduler backup` for events and `docker compose exec backend python entry.py alembic current` for schema revision. Liveness checks the process. Readiness queries the schema. Alert on repeated errors, abnormal latency, stale heartbeats, old queued exports, failed mail and missing recent backups. Use X-Request-ID to correlate API responses with logs. Workers retry report jobs up to five times and email up to six times. SMTP cannot guarantee exactly-once delivery after a crash. Roll back application images only after checking schema compatibility.

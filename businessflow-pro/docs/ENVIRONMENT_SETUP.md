# Environment setup

Compose reads .env at the repository root. Manual installations use backend/.env or exported environment variables. Never check these files into source control. Root .env is optional for local Compose.

| Setting | Local value or behavior | When to configure |
| --- | --- | --- |
| APP_ENV | development | Set production explicitly for HTTPS deployments. Production refuses SQLite, weak-length keys and non-HTTPS app URLs |
| APP_URL | http://localhost:8080 in Docker, http://localhost:5173 for Vite | Public origin without trailing slash for email links and production origin checks |
| SECRET_KEY | Generated once by Compose or in backend/.flow-key | Preserve this key for OTP decryption. Use a secret manager for production |
| DATABASE_URL | Compose builds its own URL. Manual mode defaults to a local SQLite database | Use postgresql+psycopg and URL-encoded credentials for PostgreSQL |
| POSTGRES_PASSWORD | Optional first-run override for the restricted role | Set only before the initial database creation. Later changes require deliberate rotation |
| WEB_PORT and MAIL_PORT | 8080 and 8025 | Change both WEB_PORT and APP_URL when moving the web port |
| SESSION_EXPIRY | 43200 seconds | Remember me multiplies expiry by 14 |
| MAX_UPLOAD_SIZE | 5242880 bytes | Can lower the 5 MB limit. Increasing the environment variable alone does not lift the parser limits |
| RATE_LIMIT and RATE_LIMIT_AUTH | 600 and 20 per IP per minute per process | Add distributed enforcement for scaled deployments |
| SMTP_HOST, SMTP_PORT, EMAIL_FROM | mailpit, 1025 and a reserved example address for Compose | Obtain host, port, approved sender and credentials from your mail administrator |
| SMTP_USERNAME, SMTP_PASSWORD, SMTP_TLS | Optional development values | Use authenticated STARTTLS for production. Implicit SMTPS is unsupported |
| AI_PROVIDER | builtin | ollama or external explicitly enables model summaries |
| OLLAMA_BASE_URL, OLLAMA_MODEL | Host gateway and llama3.2 in Compose | Install an approved local model and confirm the server is reachable from the backend |
| AI_ENDPOINT, AI_MODEL, OPENAI_API_KEY | Empty | Obtain a compatible HTTPS endpoint, model ID and server key from an approved provider. Usage may incur charges |
| WEBHOOK_SECRET, WEBHOOK_COMPANY | Disabled until both are set | Configure a distinct random shared secret and one fixed target company |
| BACKUP_DIRECTORY | ./backups | Mounted daily backup destination. Choose encrypted storage |
| DEMO_PATH | demo-access.txt locally or /demo/demo-access.txt in Compose | Private location for generated accounts |

Generate random secrets with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Use separate values per purpose. APP_NAME, FRONTEND_URL, BACKEND_URL, REDIS_URL, LOG_LEVEL and the example database labels document deployment defaults. Changing these labels alone does not reconfigure routing, logging or the fixed Compose role and database. Redis is optional and unused by the SQL outbox. The app stores attachments in the database. There is no client-side API key configuration.

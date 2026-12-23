# Security review checklist

## Implemented controls

- Argon2id hashes, opaque random cookies, hashed session and reset tokens, expiration, logout, password rotation, optional encrypted TOTP secrets and session revocation.
- Same-origin frontend, mandatory custom mutation header, SameSite cookies, no permissive cross-origin middleware, cross-site checks and Secure cookies when APP_ENV is production.
- Role and company checks on the server, ownership restrictions, tenant-scoped file access, short-lived read-only API keys and signed metadata webhooks.
- Parameterized SQLAlchemy operations. HTML is rendered as text through React. Report cells starting with formula characters are escaped. Image uploads are decoded and re-encoded. PDFs are served as downloads. Files stay in the database.
- Unique business identifiers, transactional operations and append-only posting APIs. Audits store business values, the actor and request metadata. Treat logs, audit payloads and backups as sensitive.
- Single-use links are hashed in the tokens table. The email queue temporarily contains link text until delivery. Mailpit is private development infrastructure.

## Before allowing real data

- [ ] Obtain an independent security assessment of permissions, financial authorization and data handling. Define retention and deletion policies, consent for AI and a recovery procedure for lost authenticators.
- [ ] Provision private PostgreSQL and restricted application roles. Consider row-level policies, composite tenant foreign keys and separate migration privileges. The current isolation boundary is application code plus ordinary database constraints.
- [ ] Use TLS at the public edge, preserve the exact app origin, restrict forwarded IP headers to trusted proxies and set strong security headers. Do not expose Mailpit, Redis, database ports, backup volumes or debug logs.
- [ ] Keep production secrets outside the image, disallow online demos, retain OTP key backups separately and monitor failed deliveries. Email verification gates invitations. Company registration permits use before verification.
- [ ] Add malware scanning, quarantine and retention controls for stored documents. The PDF check verifies a format signature only. Sanitize sensitive exports before sharing.
- [ ] Review npm audit and pip-audit results, refresh dependencies and rebuild in CI. Monitor session and OTP attempts across replicas. The in-process throttle is local to a single running API.
- [ ] Verify both restore and failover from encrypted, off-host backups. Test key rotation and the permissions of restored data. Restrict developer shell access.

This implementation has no independent compliance certification, penetration assessment or production approval.

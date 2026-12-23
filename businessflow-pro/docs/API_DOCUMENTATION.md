# REST interface

Base path `/api/v1`. See [the bundled API schema](openapi.json) or open /docs on the running API. Health routes are outside the prefix. The frontend and API share one origin. For every mutation except the signed webhook include `X-Flow: 1`. Send the HttpOnly cookie obtained by signing in. Supplying X-Workspace with a mutation detects a stale tab. A header never grants access to a company.

## Example in a browser console on your local signed-in workspace

The following creates a synthetic customer. Use a test company.

```js
const response = await fetch('/api/v1/customers', {
  method: 'POST',
  headers: {'Content-Type':'application/json', 'X-Flow':'1', 'Idempotency-Key':crypto.randomUUID()},
  body: JSON.stringify({name:'Demo Buyer',city:'Pune',email:'buyer@example.org'})
})
const customer = await response.json()
console.log(customer.id, customer.name)
```

An illustrative subset of the 201 response follows. IDs depend on the database.

```json
{"id":1,"name":"Demo Buyer","status":"Active","details":{"city":"Pune","email":"buyer@example.org"}}
```

## Endpoints

| Method | Relative path | Behavior |
| --- | --- | --- |
| POST | /auth/register, /auth/login | Name, company, email and password for signup. Login uses email, password and optional code and remember |
| GET | /auth/me, /auth/session | Require an active account or return optional session information respectively |
| POST | /auth/forgot, /auth/reset, /auth/verify, /auth/invite | Request a link or redeem one-time tokens |
| POST | /account/{action} | logout, profile, verify, password, setup, otp, disable-otp, deactivate, company, switch, invite, role |
| GET | /dashboard, /analytics | Query start and end in YYYY-MM-DD plus optional interval day, week, month or year |
| GET, POST | /{kind} | Tenant list or create a supported record |
| GET, PATCH | /{kind}/{id} | Details with relationships or allowed edits |
| POST | /{kind}/{id}/{action} | archive, note, stage, convert, return, receive, approve or terms as applicable |
| GET | /documents/{kind}/{id} | Download invoice or order PDF |
| POST | /invoices/{id}/email | Queue an invoice for the customer |
| GET | /templates/{kind}.{fmt} | Obtain a CSV or Excel example |
| POST | /import/{kind} | Multipart file, JSON mapping and confirm flag |
| GET | /imports/{id}/errors | CSV row failures |
| GET, POST | /reconciliation, /reconciliation/allocate | Read comparison or replace allocations for a single payout |
| POST | /discrepancies | Case key, priority, owner, status, note, loss and incremental recovery |
| GET, POST | /anomalies | Read flags or change review status with key and status |
| GET | /forecasting | days of 7, 30 or 90 and optional product_id for a series |
| GET, POST | /assistant | History or a thread and question. A clear flag deletes that thread |
| GET | /reports, /reports/{kind}.{fmt} | Role-specific report catalog or file with optional start and end |
| GET, POST | /reports/queue | List personal jobs or enqueue kind, fmt, start and end |
| GET | /reports/download/{id} | Download a ready job belonging to this membership and role |
| GET, POST | /notifications | List personal alerts. POST an id or an empty object to mark all read |
| GET | /team, /integrations, /audit | Administrator data |
| POST | /settings, /integrations/keys | Configure company or generate a key. An id revokes a key |
| POST, GET | /files/{entity}/{id}, /files/{id} | Upload multipart file or download after checking access |
| POST | /webhooks | Signed event metadata only |

Collections include customers, leads, tasks, products, suppliers, employees, departments, purchases, movements, orders, invoices, expenses, payments, ledger, expected, settlements, cases, imports, events, audit and keys. Some are read only. Generic collection routes share OpenAPI definitions. List queries accept page, limit from 1 to 250, q, sort, desc, status, start and end. Responses contain rows and total. Money may be a decimal string. Use decimal arithmetic in client integrations.

### Typical order payload

```json
{"customer_id":1,"items":[{"product_id":1,"qty":2}],"discount":"20.00","shipping":"12.00","method":"UPI","tax_mode":"CGST + SGST"}
```

Use IDs from the active workspace. A stage change uses `{"status":"Confirmed"}`. Reuse the same Idempotency-Key when retrying a create, action or investigation after a network timeout. A different payload under the same key returns 409. Imports also compare file SHA-256. Codes include 401 session invalid, 403 denied, 404 missing or foreign record, 409 conflict, 422 validation error, and 429 throttled. Inspect detail and X-Request-ID.

### Integrations

Admin keys are shown once, expire after 30 days and permit GET on one collection only. Use X-Api-Key and no session cookie. For webhooks configure WEBHOOK_COMPANY and WEBHOOK_SECRET server-side. The body is JSON with id and type. Send X-Signature as the hexadecimal HMAC-SHA256 over raw request bytes. Duplicate event IDs are ignored within that company. The receiver stores metadata only. It does not implement any particular provider's signing protocol or financial posting. For Power BI use a reviewed, company-scoped export with personal fields removed, such as a profit-loss CSV.

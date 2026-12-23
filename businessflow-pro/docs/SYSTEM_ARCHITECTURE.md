# System architecture

BusinessFlow is a modular monolith. One HTTP service owns the data model and transactions. Separate processes use the same business modules for scheduled work. This makes stock changes, invoice creation and journal posting atomic without distributed transactions.

## Runtime

```mermaid
flowchart TD
 UI[React and TanStack Query] --> HTTP[FastAPI router]
 HTTP --> Auth[Authentication and permissions]
 Auth --> Repo[Tenant repository]
 Repo --> Trade[Commerce services]
 Repo --> Recon[Reconciliation]
 Repo --> BI[Analytics and forecasts]
 Trade --> SQL[(PostgreSQL)]
 Recon --> SQL
 BI --> SQL
 Jobs[Worker and scheduler] <--> SQL
```

## Context diagram, level 0

```mermaid
flowchart TD
 Staff[Staff and administrators] -->|Business commands| BF((BusinessFlow Pro))
 BF -->|Dashboards and documents| Staff
 Finance[Finance team] -->|Approved terms and payout files| BF
 BF -->|Exceptions for review| Finance
 BF -->|Queued messages| Mail[Mail service]
 Source[External event sender] -->|Signed metadata| BF
```

## Processes, level 1

```mermaid
flowchart TD
 User[Authorized member] --> CRM[Customers and tasks]
 CRM --> Order[Order and reserve]
 Order --> Stock[(Inventory movements)]
 Order --> Invoice[Invoice and delivery]
 Invoice --> Ledger[(Financial postings)]
 Payout[Payout report] --> Check[Validation and mapping]
 Check --> Match[Settlement matching]
 Invoice --> Match
 Match --> Cases[(Investigations)]
 Cases --> Report[Reports and insights]
 Ledger --> Report
```

## Authentication

```mermaid
sequenceDiagram
 participant Browser
 participant API
 participant Database
 Browser->>API: Email, password and optional OTP
 API->>Database: Find account and membership
 API->>API: Verify Argon2id and OTP
 alt Authorized
 API->>Database: Store hashed session and expiry
 API-->>Browser: HttpOnly session cookie
 Browser->>API: Cookie and request header
 API->>Database: Resolve membership on every request
 else Access denied
 API-->>Browser: Generic authentication error
 end
```

## Order processing

```mermaid
stateDiagram-v2
 [*] --> Draft
 [*] --> Pending
 Draft --> Pending
 Pending --> Confirmed
 Confirmed --> Processing
 Processing --> Packed
 Packed --> Shipped
 Shipped --> Delivered
 Draft --> Cancelled
 Pending --> Cancelled
 Confirmed --> Cancelled
 Processing --> Cancelled
 Packed --> Cancelled
 Delivered --> PartiallyReturned
 Delivered --> Returned
 PartiallyReturned --> Returned
```

## Inventory

```mermaid
flowchart TD
 Change[Stock command] --> Lock[Lock active company]
 Lock --> Check{Sufficient free stock?}
 Check -->|No| Rollback[Reject transaction]
 Check -->|Yes| Event{Event}
 Event -->|Order| Reserve[Hold units in Main]
 Event -->|Cancel| Release[Release holds]
 Event -->|Ship| Dispatch[Remove units and holds]
 Event -->|Received| Inspect{Resellable?}
 Inspect -->|Yes| Restock[Add accepted quantity]
 Inspect -->|No| Credit[Credit only]
 Reserve --> Ledger[(Movements)]
 Release --> Ledger
 Dispatch --> Ledger
 Restock --> Ledger
```

## Company isolation

```mermaid
flowchart TD
 Cookie[Opaque session] --> User[Active user and company]
 User --> Member{Active membership?}
 Member -->|No| Refuse[Reject]
 Member -->|Yes| Grant{Permission for action?}
 Grant -->|No| Refuse
 Grant -->|Yes| Scope[Company and ownership constraints]
 Scope --> Data[(Records and files)]
 Scope --> Report[Reports]
 Scope --> Tools[Assistant queries]
```

All tenant reads start from a repository filter on company_id. Commands additionally check ownership or role. All writes in the context share a SQL transaction and serialize on the company's row. SQLite uses BEGIN IMMEDIATE for writes. PostgreSQL is preferred for concurrent use. The coarse lock limits write throughput within one company. Large exports should use the separate worker.

Further diagrams cover [settlement matching](RECONCILIATION_LOGIC.md), [the assistant](AI_AND_ML_DOCUMENTATION.md), [deployment](DEPLOYMENT.md) and [database relationships](DATABASE_SCHEMA.md).

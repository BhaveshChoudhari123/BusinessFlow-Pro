# Database schema

The diagrams share entity names across domains. Mandatory and optional foreign keys are included. The dictionary below lists every physical column. PostgreSQL DDL in schema.sql is for review. Run Alembic for installation.

## Identity and membership

```mermaid
erDiagram
    companies {
        int id PK
    }
    users {
        int id PK
    }
    memberships {
        int id PK
        int company_id FK
        int user_id FK
    }
    companies ||--o{ memberships : "company_id"
    users ||--o{ memberships : "user_id"
    sessions {
        int id PK
        int company_id FK
        int user_id FK
    }
    companies ||--o{ sessions : "company_id"
    users ||--o{ sessions : "user_id"
    tokens {
        int id PK
        int company_id FK
    }
    companies |o--o{ tokens : "company_id"
    keys {
        int id PK
        int company_id FK
        int user_id FK
    }
    companies ||--o{ keys : "company_id"
    users ||--o{ keys : "user_id"
    events {
        int id PK
        int company_id FK
    }
    companies ||--o{ events : "company_id"
    outbox {
        int id PK
        int company_id FK
    }
    companies |o--o{ outbox : "company_id"
    heartbeats {
        int id PK
    }
```

## People and collaboration

```mermaid
erDiagram
    employees {
        int id PK
        int company_id FK
        int member_id FK
    }
    companies ||--o{ employees : "company_id"
    memberships |o--o{ employees : "member_id"
    departments {
        int id PK
        int company_id FK
    }
    companies ||--o{ departments : "company_id"
    customers {
        int id PK
        int company_id FK
        int owner FK
    }
    companies ||--o{ customers : "company_id"
    memberships |o--o{ customers : "owner"
    leads {
        int id PK
        int company_id FK
        int customer_id FK
        int owner FK
    }
    companies ||--o{ leads : "company_id"
    customers |o--o{ leads : "customer_id"
    memberships |o--o{ leads : "owner"
    tasks {
        int id PK
        int company_id FK
        int owner FK
    }
    companies ||--o{ tasks : "company_id"
    memberships ||--o{ tasks : "owner"
    notes {
        int id PK
        int author FK
        int company_id FK
    }
    users ||--o{ notes : "author"
    companies ||--o{ notes : "company_id"
    files {
        int id PK
        int company_id FK
    }
    companies ||--o{ files : "company_id"
    notifications {
        int id PK
        int company_id FK
        int member_id FK
    }
    companies ||--o{ notifications : "company_id"
    memberships ||--o{ notifications : "member_id"
    messages {
        int id PK
        int author FK
        int company_id FK
    }
    users ||--o{ messages : "author"
    companies ||--o{ messages : "company_id"
```

## Stock and purchasing

```mermaid
erDiagram
    products {
        int id PK
        int company_id FK
        int supplier_id FK
    }
    companies ||--o{ products : "company_id"
    suppliers |o--o{ products : "supplier_id"
    bins {
        int id PK
        int company_id FK
        int product_id FK
    }
    companies ||--o{ bins : "company_id"
    products ||--o{ bins : "product_id"
    movements {
        int id PK
        int actor FK
        int company_id FK
        int product_id FK
    }
    users ||--o{ movements : "actor"
    companies ||--o{ movements : "company_id"
    products ||--o{ movements : "product_id"
    suppliers {
        int id PK
        int company_id FK
    }
    companies ||--o{ suppliers : "company_id"
    purchases {
        int id PK
        int company_id FK
        int supplier_id FK
    }
    companies ||--o{ purchases : "company_id"
    suppliers ||--o{ purchases : "supplier_id"
    purchase_items {
        int id PK
        int company_id FK
        int product_id FK
        int purchase_id FK
    }
    companies ||--o{ purchase_items : "company_id"
    products ||--o{ purchase_items : "product_id"
    purchases ||--o{ purchase_items : "purchase_id"
    receipts {
        int id PK
        int company_id FK
        int item_id FK
        int purchase_id FK
    }
    companies ||--o{ receipts : "company_id"
    purchase_items ||--o{ receipts : "item_id"
    purchases ||--o{ receipts : "purchase_id"
```

## Sales and finance

```mermaid
erDiagram
    orders {
        int id PK
        int company_id FK
        int customer_id FK
    }
    companies ||--o{ orders : "company_id"
    customers ||--o{ orders : "customer_id"
    items {
        int id PK
        int company_id FK
        int order_id FK
        int product_id FK
    }
    companies ||--o{ items : "company_id"
    orders ||--o{ items : "order_id"
    products ||--o{ items : "product_id"
    history {
        int id PK
        int actor FK
        int company_id FK
        int order_id FK
    }
    users ||--o{ history : "actor"
    companies ||--o{ history : "company_id"
    orders ||--o{ history : "order_id"
    returns {
        int id PK
        int company_id FK
        int item_id FK
        int order_id FK
    }
    companies ||--o{ returns : "company_id"
    items ||--o{ returns : "item_id"
    orders ||--o{ returns : "order_id"
    invoices {
        int id PK
        int company_id FK
        int order_id FK
    }
    companies ||--o{ invoices : "company_id"
    orders ||--o{ invoices : "order_id"
    payments {
        int id PK
        int company_id FK
        int order_id FK
        int purchase_id FK
    }
    companies ||--o{ payments : "company_id"
    orders |o--o{ payments : "order_id"
    purchases |o--o{ payments : "purchase_id"
    expenses {
        int id PK
        int company_id FK
    }
    companies ||--o{ expenses : "company_id"
    ledger {
        int id PK
        int actor FK
        int company_id FK
        int order_id FK
    }
    users ||--o{ ledger : "actor"
    companies ||--o{ ledger : "company_id"
    orders |o--o{ ledger : "order_id"
```

## Settlement review and controls

```mermaid
erDiagram
    expected {
        int id PK
        int company_id FK
        int order_id FK
    }
    companies ||--o{ expected : "company_id"
    orders |o--o{ expected : "order_id"
    settlements {
        int id PK
        int company_id FK
    }
    companies ||--o{ settlements : "company_id"
    allocations {
        int id PK
        int company_id FK
        int expected_id FK
        int settlement_id FK
    }
    companies ||--o{ allocations : "company_id"
    expected ||--o{ allocations : "expected_id"
    settlements ||--o{ allocations : "settlement_id"
    cases {
        int id PK
        int company_id FK
        int owner FK
    }
    companies ||--o{ cases : "company_id"
    memberships |o--o{ cases : "owner"
    recoveries {
        int id PK
        int case_id FK
        int company_id FK
    }
    cases ||--o{ recoveries : "case_id"
    companies ||--o{ recoveries : "company_id"
    reviews {
        int id PK
        int company_id FK
    }
    companies ||--o{ reviews : "company_id"
    imports {
        int id PK
        int company_id FK
    }
    companies ||--o{ imports : "company_id"
    audit {
        int id PK
        int actor FK
        int company_id FK
    }
    users |o--o{ audit : "actor"
    companies ||--o{ audit : "company_id"
    commands {
        int id PK
        int actor FK
        int company_id FK
    }
    users ||--o{ commands : "actor"
    companies ||--o{ commands : "company_id"
    exports {
        int id PK
        int company_id FK
        int member_id FK
    }
    companies ||--o{ exports : "company_id"
    memberships ||--o{ exports : "member_id"
```

## Dictionary

Required fields have an asterisk. Dates are ISO business dates. Creation and update timestamps are UTC. Per-company reference uniqueness lives in the database. Application services verify tenant ownership before using foreign keys. Notes and files use an entity and record ID checked at the application boundary.

| Table | Columns | Unique keys |
| --- | --- | --- |
| companies | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;name&#96; VARCHAR&#42;, &#96;settings&#96; JSON, &#96;demo&#96; BOOLEAN | Primary ID |
| heartbeats | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;process&#96; VARCHAR | process |
| users | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;email&#96; VARCHAR&#42;, &#96;name&#96; VARCHAR&#42;, &#96;password_hash&#96; VARCHAR&#42;, &#96;verified&#96; BOOLEAN, &#96;active&#96; BOOLEAN, &#96;otp&#96; VARCHAR, &#96;photo&#96; BLOB, &#96;preferences&#96; JSON | email |
| audit | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;actor&#96; INTEGER, &#96;entity&#96; VARCHAR&#42;, &#96;record_id&#96; INTEGER&#42;, &#96;request_id&#96; VARCHAR&#42;, &#96;ip&#96; VARCHAR&#42; | Primary ID |
| commands | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;key&#96; VARCHAR&#42;, &#96;result&#96; JSON&#42;, &#96;actor&#96; INTEGER&#42;, &#96;fingerprint&#96; VARCHAR&#42; | company_id + key |
| departments | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42; | company_id + name |
| events | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;external_id&#96; VARCHAR&#42; | company_id + external_id |
| expenses | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;category&#96; VARCHAR&#42;, &#96;amount&#96; NUMERIC(18,2)&#42;, &#96;method&#96; VARCHAR&#42; | Primary ID |
| files | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;entity&#96; VARCHAR&#42;, &#96;record_id&#96; INTEGER&#42;, &#96;mime&#96; VARCHAR&#42;, &#96;content&#96; BLOB&#42;, &#96;storage_key&#96; VARCHAR&#42; | company_id + storage_key |
| imports | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;fingerprint&#96; VARCHAR&#42;, &#96;source&#96; VARCHAR&#42; | company_id + fingerprint |
| keys | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;user_id&#96; INTEGER&#42;, &#96;digest&#96; VARCHAR, &#96;scope&#96; VARCHAR&#42;, &#96;expires&#96; DATETIME&#42; | digest |
| memberships | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;user_id&#96; INTEGER&#42;, &#96;role&#96; VARCHAR&#42; | company_id + user_id |
| messages | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;author&#96; INTEGER&#42;, &#96;thread&#96; VARCHAR&#42;, &#96;question&#96; VARCHAR&#42;, &#96;answer&#96; VARCHAR&#42; | Primary ID |
| notes | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;entity&#96; VARCHAR&#42;, &#96;record_id&#96; INTEGER&#42;, &#96;author&#96; INTEGER&#42; | Primary ID |
| outbox | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;recipient&#96; VARCHAR&#42;, &#96;subject&#96; VARCHAR&#42;, &#96;body&#96; VARCHAR&#42;, &#96;attachment&#96; BLOB, &#96;tries&#96; INTEGER, &#96;next_at&#96; DATETIME, &#96;sent&#96; BOOLEAN, &#96;company_id&#96; INTEGER, &#96;dedupe&#96; VARCHAR | dedupe |
| reviews | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42; | company_id + name |
| sessions | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;user_id&#96; INTEGER&#42;, &#96;digest&#96; VARCHAR, &#96;expires&#96; DATETIME&#42; | digest |
| settlements | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;reference&#96; VARCHAR&#42;, &#96;amount&#96; NUMERIC(18,2)&#42;, &#96;source&#96; VARCHAR&#42; | company_id + name |
| suppliers | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42; | Primary ID |
| tokens | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;digest&#96; VARCHAR, &#96;kind&#96; VARCHAR&#42;, &#96;email&#96; VARCHAR&#42;, &#96;role&#96; VARCHAR, &#96;company_id&#96; INTEGER, &#96;expires&#96; DATETIME&#42; | digest |
| cases | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;priority&#96; VARCHAR&#42;, &#96;owner&#96; INTEGER, &#96;recovered&#96; NUMERIC(18,2)&#42;, &#96;loss&#96; NUMERIC(18,2)&#42; | company_id + name |
| customers | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;owner&#96; INTEGER | Primary ID |
| employees | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;member_id&#96; INTEGER | Primary ID |
| exports | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;member_id&#96; INTEGER&#42;, &#96;role&#96; VARCHAR&#42;, &#96;fmt&#96; VARCHAR&#42;, &#96;start&#96; VARCHAR&#42;, &#96;end&#96; VARCHAR&#42;, &#96;content&#96; BLOB, &#96;tries&#96; INTEGER, &#96;next_at&#96; DATETIME | Primary ID |
| notifications | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;member_id&#96; INTEGER&#42;, &#96;target&#96; VARCHAR&#42;, &#96;code&#96; VARCHAR&#42; | member_id + code |
| products | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;sku&#96; VARCHAR&#42;, &#96;category&#96; VARCHAR&#42;, &#96;supplier_id&#96; INTEGER, &#96;price&#96; NUMERIC(18,2)&#42;, &#96;cost&#96; NUMERIC(18,2)&#42;, &#96;tax&#96; NUMERIC(18,2)&#42;, &#96;stock&#96; INTEGER&#42;, &#96;reserved&#96; INTEGER&#42;, &#96;reorder&#96; INTEGER&#42; | company_id + sku |
| purchases | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;supplier_id&#96; INTEGER&#42;, &#96;due&#96; VARCHAR&#42;, &#96;amount&#96; NUMERIC(18,2)&#42;, &#96;paid&#96; NUMERIC(18,2)&#42;, &#96;received&#96; NUMERIC(18,2)&#42; | company_id + name |
| tasks | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;owner&#96; INTEGER&#42;, &#96;due&#96; VARCHAR&#42; | Primary ID |
| bins | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;product_id&#96; INTEGER&#42;, &#96;qty&#96; INTEGER&#42; | company_id + product_id + name |
| leads | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;owner&#96; INTEGER, &#96;amount&#96; NUMERIC(18,2)&#42;, &#96;due&#96; VARCHAR, &#96;customer_id&#96; INTEGER | Primary ID |
| movements | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;product_id&#96; INTEGER&#42;, &#96;before&#96; INTEGER&#42;, &#96;change&#96; INTEGER&#42;, &#96;after&#96; INTEGER&#42;, &#96;reserved&#96; INTEGER&#42;, &#96;reason&#96; VARCHAR&#42;, &#96;actor&#96; INTEGER&#42; | Primary ID |
| orders | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;customer_id&#96; INTEGER&#42;, &#96;method&#96; VARCHAR&#42;, &#96;subtotal&#96; NUMERIC(18,2)&#42;, &#96;discount&#96; NUMERIC(18,2)&#42;, &#96;tax&#96; NUMERIC(18,2)&#42;, &#96;shipping&#96; NUMERIC(18,2)&#42;, &#96;amount&#96; NUMERIC(18,2)&#42;, &#96;paid&#96; NUMERIC(18,2)&#42;, &#96;returned&#96; NUMERIC(18,2)&#42;, &#96;refunded&#96; NUMERIC(18,2)&#42;, &#96;payment_status&#96; VARCHAR&#42; | company_id + name |
| purchase_items | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;purchase_id&#96; INTEGER&#42;, &#96;product_id&#96; INTEGER&#42;, &#96;qty&#96; INTEGER&#42;, &#96;received&#96; INTEGER&#42;, &#96;cost&#96; NUMERIC(18,2)&#42; | Primary ID |
| recoveries | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;case_id&#96; INTEGER&#42;, &#96;amount&#96; NUMERIC(18,2)&#42; | Primary ID |
| expected | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;order_id&#96; INTEGER, &#96;gross&#96; NUMERIC(18,2)&#42;, &#96;refund&#96; NUMERIC(18,2)&#42;, &#96;commission&#96; NUMERIC(18,2)&#42;, &#96;fees&#96; NUMERIC(18,2)&#42;, &#96;deductions&#96; NUMERIC(18,2)&#42;, &#96;amount&#96; NUMERIC(18,2)&#42; | company_id + order_id, company_id + name |
| history | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;order_id&#96; INTEGER&#42;, &#96;actor&#96; INTEGER&#42; | Primary ID |
| invoices | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;order_id&#96; INTEGER&#42;, &#96;due&#96; VARCHAR&#42;, &#96;amount&#96; NUMERIC(18,2)&#42;, &#96;balance&#96; NUMERIC(18,2)&#42; | company_id + order_id, company_id + name |
| items | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;order_id&#96; INTEGER&#42;, &#96;product_id&#96; INTEGER&#42;, &#96;qty&#96; INTEGER&#42;, &#96;returned&#96; INTEGER&#42;, &#96;price&#96; NUMERIC(18,2)&#42;, &#96;cost&#96; NUMERIC(18,2)&#42;, &#96;tax_rate&#96; NUMERIC(18,2)&#42;, &#96;tax&#96; NUMERIC(18,2)&#42;, &#96;discount&#96; NUMERIC(18,2)&#42;, &#96;amount&#96; NUMERIC(18,2)&#42; | Primary ID |
| ledger | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;order_id&#96; INTEGER, &#96;account&#96; VARCHAR&#42;, &#96;amount&#96; NUMERIC(18,2)&#42;, &#96;actor&#96; INTEGER&#42; | Primary ID |
| payments | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;order_id&#96; INTEGER, &#96;purchase_id&#96; INTEGER, &#96;method&#96; VARCHAR&#42;, &#96;amount&#96; NUMERIC(18,2)&#42; | company_id + name |
| receipts | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;purchase_id&#96; INTEGER&#42;, &#96;item_id&#96; INTEGER&#42;, &#96;qty&#96; INTEGER&#42;, &#96;amount&#96; NUMERIC(18,2)&#42; | Primary ID |
| allocations | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;expected_id&#96; INTEGER&#42;, &#96;settlement_id&#96; INTEGER&#42;, &#96;amount&#96; NUMERIC(18,2)&#42; | company_id + settlement_id + expected_id |
| returns | &#96;id&#96; INTEGER&#42;, &#96;created_at&#96; DATETIME&#42;, &#96;updated_at&#96; DATETIME&#42;, &#96;company_id&#96; INTEGER&#42;, &#96;name&#96; VARCHAR&#42;, &#96;date&#96; VARCHAR(10)&#42;, &#96;status&#96; VARCHAR&#42;, &#96;details&#96; JSON&#42;, &#96;order_id&#96; INTEGER&#42;, &#96;item_id&#96; INTEGER&#42;, &#96;qty&#96; INTEGER&#42;, &#96;amount&#96; NUMERIC(18,2)&#42;, &#96;condition&#96; VARCHAR&#42; | Primary ID |

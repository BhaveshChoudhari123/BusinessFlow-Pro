# Software requirements specification

## Interfaces and dependencies

The browser must support modern JavaScript, secure contexts for clipboard and UUID APIs, cookies and file downloads. Python 3.12 runs the API and workers. PostgreSQL 16 is the primary durable store. SQLite provides a small local alternative. Node.js 24 builds the frontend. Docker is an installation option. Optional email and AI services are server-configured.

## Required behavior

1. Authenticate a member, load the active company and check permissions for every protected request. Enforce customer, task and order ownership where applicable.
2. Validate positive whole quantities, bounded monetary inputs, unique references and permitted transitions. Reject stale or inaccessible state. Roll back all dependent writes on failure.
3. Reserve inventory, dispatch once, release eligible cancellations and accept item-level returns within sold quantities. Preserve original sale amounts.
4. Distinguish revenue, collection, refunds and settlement deposits. Preserve terms and manual investigation outcomes.
5. Validate and preview CSV and XLSX rows before confirmation. Provide row errors and transactional successful rows. Use the standard save service for imports.
6. Render role-aware dashboards, reports, alerts, anomaly reviews, historical forecasts and authorized read-only answers. Degrade gracefully when optional providers fail.
7. Make permanent state explicit. Do not reseed, delete business data or publish records at startup.

## Operational objectives and constraints

Measure browser and API behavior in a named environment. The goals are an initial dashboard below three seconds and common API responses below 500 ms. These are targets, not an SLA. An import is bounded to 5 MB and 5,000 rows. The selection window is at most 1,827 days. Jobs have bounded retries. A company write lock favors consistency over maximum write throughput. See TEST_REPORT.md and PROGRESS.md for coverage and gaps.

# Administration and access

Create an account, open the verification message, then use Team management to invite a colleague. Existing account holders accept with their own password and authenticator code when enabled. New users choose a password. The company switcher lists active memberships. New companies have no business records. A role change signs the affected member out of that company and revokes their keys.

| Capability | Admin | Manager | Accountant | Employee |
| --- | --- | --- | --- | --- |
| Companies, role assignments, integrations, audit exports | Manage | No | No | No |
| Customers | Manage | Manage | Read | Create and edit own assignments |
| Leads, employees, departments | Manage | Manage | No | No |
| Tasks | Manage | Manage | No | Assigned status, comments and files |
| Inventory and suppliers | Manage | Manage | Read | Available stock and selling price |
| Purchase receipts | Manage | Manage | Read | No |
| Orders, cancellation and returns | Manage | Manage | Read | Create and view own orders |
| Invoices, expenses and ledger | Manage | Read | Manage | No |
| Payments, refunds and investigations | Manage | No | Manage | No |
| Forecast | Yes | Yes | No | No |
| Reports | All | Operational and permitted finance | Permitted finance and related records | No |
| Flow AI | Authorized data | Authorized data | Authorized data | Low-stock queries |

The role matrix is fixed in code. Employee access to order totals is necessary for quoting. Internal unit cost, collection records and finance reports are restricted. Employee records alone never grant access. Use Remove via the role selector to revoke a membership. Assign a second administrator before deactivating an owner.

Profile supports password changes, an image, notification preferences and time-based one-time passwords. Store the enrollment secret privately. Changing password or OTP status invalidates sessions. There is no automated lost-authenticator recovery. Plan an administrative recovery process before enforcing MFA.

Review Audit logs by name and date. Review queue status in Reports and failed email count under Integrations. Monitor separate scheduler and worker processes. A queued email requires a reachable SMTP destination.

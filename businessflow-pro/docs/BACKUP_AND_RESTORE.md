# Backup and restore

Run from the repository root. Keep files outside version control. The database includes uploads, contact information, password hashes and queued messages. Use encrypted restricted storage and retain the application secret separately. Dumps alone do not restore an authenticator encryption key.

### Compose

```sh
sh scripts/backup.sh
sh scripts/restore.sh backups/REPLACE_WITH_FILENAME.dump restore_review
docker compose exec db psql -U postgres -d restore_review -c "select count(*), sum(amount) from orders"
```

When using Windows, run BACKUP_WINDOWS.bat. Then run RESTORE_WINDOWS.bat and enter the path to a dump without quotes. Confirmation creates a separate database. Neither launcher overwrites active data. Use the backups path printed by the command. The Compose daily job waits 24 hours after startup before each dump. Frequent restarts can delay it. Monitor timestamps and use a dedicated production schedule for higher assurance.

### Native PostgreSQL

Set PGDATABASE, PGUSER, PGHOST and PGPORT to the intended local database. Use secure client authentication and an administrative role able to create a separate database. The same shell scripts detect PGDATABASE and call the native utilities. Confirm that the target does not exist. Each restore command uses a single transaction and refuses existing names. On manual SQLite, stop every process and use the SQLite backup API to another file. PostgreSQL scripts do not handle SQLite.

### Verification

Compare row counts and sums of orders, customers, payments and journal entries. Inspect attachments, memberships, invoice generation and random inventory balances. Test the restored database in a separate environment with SMTP and webhooks disabled. Treat restored sessions and pending messages as sensitive. Never cut over without owner approval, a maintenance window and a current backup. Retain the original database for rollback. Neither the app nor the provided scripts performs an automatic cutover.

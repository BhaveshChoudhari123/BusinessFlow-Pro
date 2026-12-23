#!/bin/sh
set -eu
# Runs only for an empty PostgreSQL volume. Variables are quoted by psql.
psql -v ON_ERROR_STOP=1 -U postgres -d businessflow -v app_pass="$(cat /run/flow/dbpass)" <<'SQL'
CREATE ROLE flow LOGIN PASSWORD :'app_pass' NOSUPERUSER NOCREATEDB NOCREATEROLE;
GRANT CONNECT ON DATABASE businessflow TO flow;
GRANT USAGE, CREATE ON SCHEMA public TO flow;
SQL

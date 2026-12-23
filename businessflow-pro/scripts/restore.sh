#!/bin/sh
set -eu
file="${1:?Provide a dump file}"
target="${2:?Choose a NEW database name}"
case "$target" in ''|*[!a-z0-9_]*) echo "Use lowercase letters, numbers and underscores";exit 2;; esac
test -s "$file"
if [ -n "${PGDATABASE:-}" ]; then
  pg_restore -l "$file" >/dev/null
  createdb "$target"
  pg_restore -e -1 --no-owner -d "$target" "$file"
else
  docker compose exec -T db pg_restore -l <"$file" >/dev/null
  docker compose exec -T db createdb -U postgres -O flow "$target"
  docker compose exec -T db pg_restore -U postgres --role=flow --no-owner -e -1 -d "$target" <"$file"
fi
echo "Restored to a new database: $target. The active database is unchanged."

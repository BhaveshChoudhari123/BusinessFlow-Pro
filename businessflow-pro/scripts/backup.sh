#!/bin/sh
set -eu
umask 077
dir="${BACKUP_DIRECTORY:-./backups}"
mkdir -p "$dir"
out="$dir/manual-$(date -u +%Y%m%d-%H%M%S)-$$.dump"
if [ -n "${PGDATABASE:-}" ]; then
  pg_dump -Fc -f "$out.tmp"
  pg_restore -l "$out.tmp" >/dev/null
else
  docker compose exec -T db pg_dump -U postgres -d businessflow -Fc >"$out.tmp"
  docker compose exec -T db pg_restore -l <"$out.tmp" >/dev/null
fi
mv "$out.tmp" "$out"
echo "$out"

#!/bin/sh
set -eu
umask 077
export PGPASSWORD="$(cat /run/flow/dbpass)"
while true; do
  sleep 86400
  target="/backups/flow-$(date -u +%Y%m%d-%H%M%S).dump"
  pg_dump -h db -U flow -d businessflow -Fc -f "$target.tmp"
  pg_restore -l "$target.tmp" >/dev/null
  mv "$target.tmp" "$target"
done

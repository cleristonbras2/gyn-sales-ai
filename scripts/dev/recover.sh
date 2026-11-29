#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

python3 scripts/dev/validate_env.py
docker compose config --quiet
db_id="$(docker compose ps --all --quiet db | head -n 1)"
if [[ -z "$db_id" ]]; then
  printf 'No existing PostgreSQL container was found. Recovery stopped without creating a database or volume.\n' >&2
  printf 'Inspect the Compose project/volume first; use scripts/dev/start.sh only after confirming the expected persisted volume.\n' >&2
  exit 2
fi

db_state="$(docker inspect --format '{{.State.Status}}' "$db_id")"
if [[ "$db_state" != running ]]; then
  docker compose start db
fi

ready=false
for _ in $(seq 1 60); do
  if docker compose exec -T db pg_isready -U "${POSTGRES_USER:-gyn_sales_ai}" -d "${POSTGRES_DB:-gyn_sales_ai}" >/dev/null 2>&1; then
    ready=true
    break
  fi
  sleep 2
done
if [[ "$ready" != true ]]; then
  printf 'Existing PostgreSQL did not become ready. No database credential or volume was changed.\n' >&2
  exit 3
fi

docker compose up -d --build --no-deps api frontend
ready=false
for _ in $(seq 1 120); do
  if curl --fail --silent --max-time 3 http://127.0.0.1:8002/health >/dev/null \
    && curl --fail --silent --max-time 3 http://127.0.0.1:3003/login >/dev/null; then
    ready=true
    break
  fi
  sleep 2
done
if [[ "$ready" != true ]]; then
  docker compose ps --all
  printf 'Application health checks did not pass. PostgreSQL was left intact. Inspect `docker compose logs --tail=80 api frontend` carefully before sharing output.\n' >&2
  exit 4
fi

docker compose ps
printf 'Recovery complete. Existing postgres_data volume was left in place.\n'

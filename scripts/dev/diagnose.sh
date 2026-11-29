#!/usr/bin/env bash
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

printf 'WORKDIR=%s\n' "$ROOT"
printf 'BRANCH=%s\n' "$(git branch --show-current 2>/dev/null || echo unavailable)"
printf 'REMOTE=%s\n' "$(git remote get-url origin 2>/dev/null || echo unavailable)"
for tool in python3 node npm docker curl psql; do
  if command -v "$tool" >/dev/null 2>&1; then
    printf '%s=available\n' "$tool"
  else
    printf '%s=missing\n' "$tool"
  fi
done
for variable in POSTGRES_PASSWORD DATABASE_URL JWT_SECRET; do
  if [[ -n "${!variable:-}" ]]; then
    printf '%s=set (value hidden)\n' "$variable"
  else
    printf '%s=unset\n' "$variable"
  fi
done

if ! command -v docker >/dev/null 2>&1; then
  printf 'Docker CLI unavailable; no container state was queried.\n'
  exit 1
fi
if ! docker info >/dev/null 2>&1; then
  printf 'Docker daemon unavailable; no containers or volumes were changed.\n'
  exit 1
fi
docker compose ps --all
if python3 scripts/dev/validate_env.py; then :; else printf 'Runtime configuration is incomplete or inconsistent (values hidden).\n'; fi
for endpoint in http://127.0.0.1:8002/health http://127.0.0.1:3002/login; do
  code="$(curl --silent --output /dev/null --write-out '%{http_code}' --max-time 5 "$endpoint" || true)"
  printf 'HTTP %s -> %s\n' "$code" "$endpoint"
done

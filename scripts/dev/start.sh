#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

python3 scripts/dev/validate_env.py
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 240 db api frontend

curl --fail --silent --show-error http://127.0.0.1:8002/health >/dev/null
curl --fail --silent --show-error http://127.0.0.1:3003/login >/dev/null
docker compose ps
printf 'GYN Sales AI is healthy: frontend :3003, API :8002. PostgreSQL remains internal to Compose.\n'

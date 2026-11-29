#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

docker compose stop frontend api db
docker compose ps --all
printf 'Services stopped. No volume was removed; postgres_data is retained.\n'

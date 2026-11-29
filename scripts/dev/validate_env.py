#!/usr/bin/env python3
"""Validate runtime settings without displaying credentials."""

from __future__ import annotations

import os
import sys
from urllib.parse import unquote, urlsplit


def validate(env: dict[str, str]) -> list[str]:
    required = ("POSTGRES_PASSWORD", "DATABASE_URL", "JWT_SECRET")
    missing = [key for key in required if not env.get(key)]
    if missing:
        return ["Missing required variables: " + ", ".join(missing)]

    errors: list[str] = []
    if len(env["JWT_SECRET"]) < 32:
        errors.append("JWT_SECRET must contain at least 32 characters.")
    try:
        parsed = urlsplit(env["DATABASE_URL"])
        username = unquote(parsed.username or "")
        password = unquote(parsed.password or "")
        database = unquote(parsed.path.lstrip("/"))
        port = parsed.port
    except ValueError:
        return errors + ["DATABASE_URL is not a valid PostgreSQL URL."]

    expected_user = env.get("POSTGRES_USER", "gyn_sales_ai")
    expected_database = env.get("POSTGRES_DB", "gyn_sales_ai")
    if parsed.scheme != "postgresql+psycopg":
        errors.append("DATABASE_URL must use postgresql+psycopg.")
    if parsed.hostname != "db" or port != 5432:
        errors.append("DATABASE_URL must target Compose service db on port 5432.")
    if username != expected_user:
        errors.append("DATABASE_URL username must match POSTGRES_USER.")
    if database != expected_database:
        errors.append("DATABASE_URL database must match POSTGRES_DB.")
    if password != env["POSTGRES_PASSWORD"]:
        errors.append("DATABASE_URL password must match POSTGRES_PASSWORD; this check never changes the persisted database password.")
    return errors


if __name__ == "__main__":
    issues = validate(dict(os.environ))
    if issues:
        for issue in issues:
            print(issue, file=sys.stderr)
        raise SystemExit(1)
    print("Required database and JWT settings are present and consistent (values hidden).")

#!/usr/bin/env python3

import unittest

from validate_env import validate


BASE = {
    "POSTGRES_DB": "gyn_sales_ai",
    "POSTGRES_USER": "gyn_sales_ai",
    "POSTGRES_PASSWORD": "test-password-not-for-use",
    "DATABASE_URL": "postgresql+psycopg://gyn_sales_ai:test-password-not-for-use@db:5432/gyn_sales_ai",
    "JWT_SECRET": "test-jwt-secret-not-for-use-with-at-least-32-chars",
}


class ValidateEnvironmentTests(unittest.TestCase):
    def test_accepts_consistent_settings(self):
        self.assertEqual(validate(BASE), [])

    def test_rejects_missing_secrets_without_echoing_values(self):
        errors = validate({})
        self.assertTrue(any("POSTGRES_PASSWORD" in error for error in errors))
        self.assertNotIn(BASE["POSTGRES_PASSWORD"], " ".join(errors))

    def test_rejects_database_password_mismatch(self):
        env = {**BASE, "DATABASE_URL": BASE["DATABASE_URL"].replace("test-password-not-for-use", "different-secret")}
        self.assertTrue(any("must match POSTGRES_PASSWORD" in error for error in validate(env)))

    def test_rejects_database_target_mismatch(self):
        env = {**BASE, "DATABASE_URL": BASE["DATABASE_URL"].replace("@db:", "@localhost:")}
        self.assertTrue(any("service db" in error for error in validate(env)))

    def test_rejects_short_jwt_secret(self):
        errors = validate({**BASE, "JWT_SECRET": "short"})
        self.assertTrue(any("JWT_SECRET" in error for error in errors))

    def test_accepts_url_encoded_password(self):
        env = {
            **BASE,
            "POSTGRES_PASSWORD": "test@password:encoded",
            "DATABASE_URL": "postgresql+psycopg://gyn_sales_ai:test%40password%3Aencoded@db:5432/gyn_sales_ai",
        }
        self.assertEqual(validate(env), [])


if __name__ == "__main__":
    unittest.main()

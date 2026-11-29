from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator, model_validator
from urllib.parse import unquote, urlsplit

class Settings(BaseSettings):
    database_url: str
    jwt_secret: str
    postgres_password: str = ""
    postgres_user: str = "gyn_sales_ai"
    postgres_db: str = "gyn_sales_ai"
    jwt_expire_minutes: int = 60
    app_mode: str = "standalone"
    erp_integration_enabled: bool = False
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, value: str) -> str:
        if len(value) < 32 or value.startswith("REPLACE_"):
            raise ValueError("JWT_SECRET deve ser aleatório e conter ao menos 32 caracteres")
        return value

    @model_validator(mode="after")
    def validate_database_credentials(self):
        parsed = urlsplit(self.database_url)
        if parsed.scheme.startswith("postgresql"):
            database_password = unquote(parsed.password or "")
            if database_password != self.postgres_password or (parsed.hostname == "db" and not self.postgres_password):
                raise ValueError("DATABASE_URL deve usar a mesma senha definida em POSTGRES_PASSWORD")
            if unquote(parsed.username or "") != self.postgres_user or parsed.path.lstrip("/") != self.postgres_db:
                raise ValueError("DATABASE_URL deve usar POSTGRES_USER e POSTGRES_DB")
        return self

settings = Settings()

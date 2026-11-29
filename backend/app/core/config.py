from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator
import secrets

class Settings(BaseSettings):
    database_url: str = "sqlite:///./dev.db"
    jwt_secret: str = ""
    jwt_expire_minutes: int = 60
    app_mode: str = "standalone"
    erp_integration_enabled: bool = False
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def make_ephemeral_secret(self):
        if not self.jwt_secret:
            self.jwt_secret = secrets.token_urlsafe(48)
        return self

settings = Settings()

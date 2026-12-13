
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# .../PrepMate/backend
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    app_name: str = "PrepMate API"
    app_version: str = "0.3.0"
    environment: str = "development"

    # Frontend URL allowed to call this API
    frontend_origin: str = "http://localhost:5173"

    # Database
    database_url: str = f"sqlite:///{(BASE_DIR / 'prepmate.db').as_posix()}"
    db_echo: bool = False

    # Authentication
    secret_key: str = "dev-only-insecure-key-change-me-in-env-file"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def validate_production_settings(self):
        if self.environment.lower() == "production":
            if self.secret_key == "dev-only-insecure-key-change-me-in-env-file":
                raise ValueError(
                    "A secure SECRET_KEY must be configured in production."
                )

            if len(self.secret_key) < 32:
                raise ValueError(
                    "Production SECRET_KEY must be at least 32 characters."
                )

            if self.frontend_origin.startswith("http://"):
                raise ValueError(
                    "Production FRONTEND_ORIGIN must use HTTPS."
                )


settings = Settings()
settings.validate_production_settings()

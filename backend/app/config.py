from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# .../PrepMate/backend
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    app_name: str = "PrepMate API"
    app_version: str = "0.3.0"
    environment: str = "development"

    # Frontend URL allowed to call this API (CORS)
    frontend_origin: str = "http://localhost:5173"

    # Database. SQLite for development; for MySQL later use e.g.
    # mysql+pymysql://user:password@localhost:3306/prepmate
    database_url: str = f"sqlite:///{(BASE_DIR / 'prepmate.db').as_posix()}"
    db_echo: bool = False  # set DB_ECHO=true in .env to print every SQL statement

    # Authentication
    # CHANGE THIS in your real .env. Generate one with:
    #   python -c "import secrets; print(secrets.token_urlsafe(48))"
    secret_key: str = "dev-only-insecure-key-change-me-in-env-file"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
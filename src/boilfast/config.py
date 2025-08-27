"""Runtime configuration utilities for boilfast."""

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    app_name: str = "boilfast API"
    version: str = "1.0.0"
    debug: bool = False

    # Security
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"

    # API behaviour
    default_page_size: int = 20
    max_page_size: int = 100

    # Deprecation / lifecycle headers
    enable_deprecation_headers: bool = True
    deprecation_docs_url: str = "/docs/migration"

    # Email (fastapi-mail)
    email_enabled: bool = False
    email_from: str = "no-reply@example.com"
    email_to_default: str = "dev@example.com"
    smtp_host: str = "localhost"
    smtp_port: int = 25
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_starttls: bool = False
    smtp_tls: bool = False
    smtp_timeout: float = 10.0

    # Redis-backed features
    redis_dsn: str = "redis://localhost:6379/0"
    rate_limit_enabled: bool = False
    cache_enabled: bool = False

    # CORS / Hosts
    cors_allow_all: bool = True
    trusted_hosts: str = "localhost,127.0.0.1"

    # Demo auth (for /token)
    # Leave empty to fall back to "demo"/"demo"
    demo_user: str = ""
    demo_password: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()

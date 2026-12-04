from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Journal 2.0"
    environment: str = "development"
    secret_key: str = "dev-only-change-me"
    database_url: str = "sqlite+aiosqlite:///./journal2.db"
    alice_email: str = "alice@example.com"
    alice_password: str = "change-me"
    bob_email: str = "bob@example.com"
    bob_password: str = "change-me"
    session_cookie: str = "journal2_session"
    secure_cookies: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

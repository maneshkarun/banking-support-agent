"""Application configuration."""

from functools import lru_cache

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load .env into os.environ so third-party SDKs (e.g. LangSmith) can read
# their env vars. pydantic-settings only uses .env for its own fields.
load_dotenv()

from pathlib import Path

print("Working directory:", Path.cwd())
print("Expected .env path:", Path(".env").resolve())
print(".env exists:", Path(".env").exists())

class Settings(BaseSettings):
    """Environment-backed application settings."""

    app_name: str = "Simple Banking API"
    database_url: str = "sqlite:///./banking.db"
    debug: bool = False

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expiry_minutes: int= 15
    refresh_token_expiry_days: int= 7

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings."""
    settings = Settings()
    print("Database URL:", settings.database_url)
    print("JWT algorithm:", settings.jwt_algorithm)
    return settings
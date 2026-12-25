from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from pydantic import computed_field
from urllib.parse import quote_plus
from functools import lru_cache

# Go up directories to the root dir where .env is stored
ROOT_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str = 'localhost'
    postgres_port: int

    @computed_field
    @property
    def database_url(self) -> str:
        encoded_password = quote_plus(self.postgres_password)  # allows special chars in passwords
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{encoded_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",  # gets .env from root
        env_file_encoding="utf-8",
        extra='ignore'    # ignores extra vars in .env not listed here
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = Settings();

# To use:
# from app.settings import get_settings
# settings = get_settings()
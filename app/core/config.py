from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ENV: str = "local"
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB: str = "logging_db"
    SUPABASE_URL: str  # e.g. https://xyzxyz.supabase.co
    CORS_ORIGINS: List[str] = ["http://localhost", "http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache()
def get_settings() -> Settings:
    return Settings()

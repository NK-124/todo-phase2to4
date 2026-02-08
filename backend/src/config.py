# [T-003] Configuration for environment variables

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str
    BETTER_AUTH_SECRET: str
    HF_API_KEY: str # Added Hugging Face API key

@lru_cache
def get_settings():
    return Settings()
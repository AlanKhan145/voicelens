import os
from functools import lru_cache


@lru_cache
def get_settings() -> "Settings":
    return Settings()


class Settings:
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql+asyncpg://voicelens:voicelens_dev@localhost:5432/voice_lens"
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    JWT_ALGORITHM: str = "RS256"
    JWT_PRIVATE_KEY: str = os.getenv("JWT_PRIVATE_KEY", "")
    JWT_PUBLIC_KEY: str = os.getenv("JWT_PUBLIC_KEY", "")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    SEARCH_SERVICE_URL: str = os.getenv(
        "SEARCH_SERVICE_URL", "http://voice-lens-search:8006"
    )
    INGEST_SERVICE_URL: str = os.getenv(
        "INGEST_SERVICE_URL", "http://voice-lens-ingest:8001"
    )

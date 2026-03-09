"""
Application configuration using Pydantic Settings.
Reads from environment variables / .env file.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # App
    app_name: str = "ActualVideoService"
    app_version: str = "1.0.0"
    debug: bool = True

    # Database
    database_url: str = "sqlite:///./videoservice.db"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True

    # CORS
    cors_origins: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # Scraper
    scrape_interval_minutes: int = 30
    max_videos_per_scrape: int = 50

    # Future real API keys (currently unused — mock scraper runs instead)
    youtube_api_key: str | None = None
    tiktok_api_key: str | None = None
    twitter_bearer_token: str | None = None


settings = Settings()

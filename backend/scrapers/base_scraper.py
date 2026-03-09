"""
Abstract base class for all platform scrapers.

Architecture overview
─────────────────────
Each platform (YouTube, TikTok, Instagram, …) gets its own scraper class
that inherits from BaseScraper and implements `fetch_trending()` and
`fetch_video()`. The VideoService calls these methods and is unaware of
which scraper is active — making it trivial to swap mock → real.

Plug-in point for real APIs
────────────────────────────
1. Copy the pattern from MockScraper.
2. Inject the API key from `settings` (it's already loaded in config.py).
3. Replace `_simulate_*` helpers with real HTTP calls using `httpx.AsyncClient`.
4. Register the new scraper in `services/video_service.py → _build_scrapers()`.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from models.video import Platform


@dataclass
class ScrapedVideo:
    """
    Flat data-transfer object produced by every scraper.
    Mirrors VideoCreate so VideoService can persist it directly.
    """
    external_id: str
    platform: Platform
    url: str
    title: str
    channel_name: str
    view_count: int
    like_count: int
    comment_count: int
    share_count: int = 0
    favorite_count: int = 0
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    channel_id: Optional[str] = None
    duration_seconds: Optional[int] = None
    tags: Optional[str] = None
    category: Optional[str] = None
    published_at: Optional[datetime] = None
    is_trending: bool = False
    is_featured: bool = False


class BaseScraper(ABC):
    """
    Contract that every platform scraper must fulfil.
    Methods are async so real implementations can use `httpx.AsyncClient`
    without blocking the event loop.
    """

    @property
    @abstractmethod
    def platform(self) -> Platform:
        """The platform this scraper targets."""
        ...

    @abstractmethod
    async def fetch_trending(self, limit: int = 20) -> List[ScrapedVideo]:
        """
        Return the top `limit` trending videos for the platform.

        Real implementation: call the platform's trending/explore endpoint.
        """
        ...

    @abstractmethod
    async def fetch_video(self, video_id: str) -> Optional[ScrapedVideo]:
        """
        Fetch a single video by its platform ID.

        Real implementation: call the platform's video-detail endpoint.
        """
        ...

"""
Mock scraper — returns realistic-looking synthetic data.

Why a mock?
───────────
• Lets the dashboard run immediately with no API keys.
• Produces deterministic-ish data useful for UI development.
• Each call adds small random deltas to simulate live metric growth,
  so velocity_score calculations in VideoService have non-zero inputs.

Swapping for a real scraper
────────────────────────────
When you're ready for a production platform:
  1. Create `scrapers/youtube_scraper.py` (or tiktok, etc.).
  2. Subclass BaseScraper, implement `fetch_trending` and `fetch_video`
     using the real API client.
  3. In `services/video_service.py → _build_scrapers()`, replace
     `MockScraper(Platform.YOUTUBE)` with `YouTubeScraper(api_key=settings.youtube_api_key)`.
"""

import asyncio
import random
import logging
from datetime import datetime, timedelta
from typing import List, Optional
from scrapers.base_scraper import BaseScraper, ScrapedVideo
from models.video import Platform

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Static seed data (titles, channels, thumbnails)
# ---------------------------------------------------------------------------

_SEED_VIDEOS: dict[Platform, List[dict]] = {
    Platform.YOUTUBE: [
        {"title": "10 Python Tips That Will Change How You Code", "channel": "Tech Insider", "category": "Technology", "tags": "python,coding,tips"},
        {"title": "Building a Full-Stack App in 2024 — Complete Guide", "channel": "CodeWithMe", "category": "Education", "tags": "fullstack,react,fastapi"},
        {"title": "The Science of Sleep — What You're Doing Wrong", "channel": "Mind Explained", "category": "Science", "tags": "sleep,health,science"},
        {"title": "I Tested Every AI Coding Tool — Here's the Winner", "channel": "Dev Diaries", "category": "Technology", "tags": "ai,coding,tools"},
        {"title": "Minimal Desk Setup Tour 2024", "channel": "WorkspaceInspo", "category": "Lifestyle", "tags": "setup,desk,productivity"},
        {"title": "Why Your React App Is Slow (And How to Fix It)", "channel": "Frontend Masters", "category": "Technology", "tags": "react,performance,optimization"},
        {"title": "Learning Rust in 30 Days — Honest Review", "channel": "CodeJourney", "category": "Education", "tags": "rust,learning,programming"},
        {"title": "The Most Beautiful National Parks in the World", "channel": "WanderlustTV", "category": "Travel", "tags": "travel,nature,parks"},
    ],
    Platform.TIKTOK: [
        {"title": "POV: You discover the perfect morning routine #productivity", "channel": "@morningvibes", "category": "Lifestyle", "tags": "morning,routine,productivity"},
        {"title": "This coding trick saves me 2 hours every day 🤯", "channel": "@codewithtok", "category": "Technology", "tags": "coding,tips,productivity"},
        {"title": "Satisfying sourdough bread time-lapse 🍞", "channel": "@breadbaking", "category": "Food", "tags": "bread,baking,satisfying"},
        {"title": "3-ingredient pasta that tastes gourmet", "channel": "@quickrecipes", "category": "Food", "tags": "pasta,recipe,quickmeal"},
        {"title": "AI art vs Human art — can you tell the difference?", "channel": "@aiart", "category": "Art", "tags": "ai,art,comparison"},
    ],
    Platform.INSTAGRAM: [
        {"title": "Golden hour in Santorini 🌅", "channel": "@wanderlustgram", "category": "Travel", "tags": "santorini,travel,goldenhour"},
        {"title": "My minimalist home office setup", "channel": "@minimaloffice", "category": "Lifestyle", "tags": "office,minimal,setup"},
        {"title": "5-minute healthy breakfast ideas", "channel": "@healthyeats", "category": "Food", "tags": "breakfast,healthy,quickrecipe"},
    ],
    Platform.TWITTER: [
        {"title": "Thread: Everything wrong with modern web development", "channel": "@devrants", "category": "Technology", "tags": "webdev,thread,opinion"},
        {"title": "How I went from $0 to $10k/month as a freelancer", "channel": "@freelancetips", "category": "Business", "tags": "freelance,money,success"},
    ],
    Platform.TWITCH: [
        {"title": "24-hour coding stream — building a SaaS from scratch", "channel": "LiveCoderXL", "category": "Technology", "tags": "coding,stream,saas"},
        {"title": "Chill lo-fi beats + coding session 🎵", "channel": "ChillDev", "category": "Music", "tags": "lofi,coding,chill"},
    ],
}

_THUMBNAIL_COLORS = ["1a1a2e", "16213e", "0f3460", "533483", "e94560", "0f4c75", "1b262c"]


class MockScraper(BaseScraper):
    """
    Simulates a platform scraper with synthetic data.
    Thread-safe: each instance is stateless; random deltas keep metrics alive.
    """

    def __init__(self, platform: Platform) -> None:
        self._platform = platform
        logger.info("MockScraper initialized for platform=%s", platform.value)

    @property
    def platform(self) -> Platform:
        return self._platform

    async def fetch_trending(self, limit: int = 20) -> List[ScrapedVideo]:
        """Return `limit` synthetic trending videos for the platform."""
        # Simulate network latency (remove when using a real API client)
        await asyncio.sleep(random.uniform(0.05, 0.15))

        seeds = _SEED_VIDEOS.get(self._platform, [])
        if not seeds:
            return []

        results: List[ScrapedVideo] = []
        for i in range(min(limit, len(seeds))):
            seed = seeds[i % len(seeds)]
            video = self._make_video(seed, index=i)
            results.append(video)

        logger.debug("MockScraper[%s] produced %d trending videos", self._platform.value, len(results))
        return results

    async def fetch_video(self, video_id: str) -> Optional[ScrapedVideo]:
        """Return a single synthetic video by ID."""
        await asyncio.sleep(random.uniform(0.02, 0.08))

        seeds = _SEED_VIDEOS.get(self._platform, [])
        if not seeds:
            return None

        # Deterministically pick a seed based on the video_id
        seed = seeds[hash(video_id) % len(seeds)]
        return self._make_video(seed, index=0, external_id=video_id)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _make_video(self, seed: dict, index: int, external_id: str | None = None) -> ScrapedVideo:
        """Construct a ScrapedVideo with plausible metric values."""
        platform_prefix = self._platform.value[:2].upper()
        ext_id = external_id or f"{platform_prefix}-{random.randint(10_000_000, 99_999_999)}"

        # Base metrics — vary by platform to feel realistic
        base_views = self._base_views()
        like_ratio = random.uniform(0.03, 0.12)
        comment_ratio = random.uniform(0.002, 0.02)
        share_ratio = random.uniform(0.001, 0.05)

        view_count = base_views + random.randint(-base_views // 10, base_views // 10)
        like_count = int(view_count * like_ratio)
        comment_count = int(view_count * comment_ratio)
        share_count = int(view_count * share_ratio)

        color = random.choice(_THUMBNAIL_COLORS)
        thumbnail = f"https://via.placeholder.com/480x270/{color}/ffffff?text={self._platform.value.upper()}"

        days_ago = random.randint(1, 90)
        published_at = datetime.utcnow() - timedelta(days=days_ago)

        return ScrapedVideo(
            external_id=ext_id,
            platform=self._platform,
            url=self._make_url(ext_id),
            title=seed["title"],
            channel_name=seed["channel"],
            description=f"Trending {seed['category']} content on {self._platform.value.capitalize()}.",
            thumbnail_url=thumbnail,
            view_count=view_count,
            like_count=like_count,
            comment_count=comment_count,
            share_count=share_count,
            favorite_count=int(like_count * random.uniform(0.1, 0.4)),
            tags=seed.get("tags"),
            category=seed.get("category"),
            published_at=published_at,
            is_trending=random.random() < 0.35,
            is_featured=random.random() < 0.15,
            duration_seconds=random.randint(30, 3600),
        )

    def _base_views(self) -> int:
        """Platform-specific view count ranges."""
        ranges = {
            Platform.YOUTUBE: (50_000, 5_000_000),
            Platform.TIKTOK: (100_000, 10_000_000),
            Platform.INSTAGRAM: (10_000, 2_000_000),
            Platform.TWITTER: (5_000, 500_000),
            Platform.TWITCH: (500, 50_000),
        }
        lo, hi = ranges.get(self._platform, (10_000, 1_000_000))
        return random.randint(lo, hi)

    def _make_url(self, ext_id: str) -> str:
        """Generate a plausible platform URL."""
        url_templates = {
            Platform.YOUTUBE: f"https://www.youtube.com/watch?v={ext_id}",
            Platform.TIKTOK: f"https://www.tiktok.com/@user/video/{ext_id}",
            Platform.INSTAGRAM: f"https://www.instagram.com/reel/{ext_id}/",
            Platform.TWITTER: f"https://twitter.com/i/status/{ext_id}",
            Platform.TWITCH: f"https://www.twitch.tv/videos/{ext_id}",
        }
        return url_templates.get(self._platform, f"https://example.com/{ext_id}")

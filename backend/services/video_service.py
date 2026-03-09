"""
VideoService — orchestrates scrapers and database persistence.

Responsibilities
────────────────
• Run all registered scrapers and upsert results into the database.
• Compute derived metrics: engagement_rate and velocity_score.
• Expose query helpers used by API routers.

Adding a real scraper
─────────────────────
1. Import your new scraper class.
2. Add it to `_build_scrapers()` — the service loop picks it up automatically.
"""

import logging
import math
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

from sqlalchemy import func, desc, asc
from sqlalchemy.orm import Session

from config import settings
from models.video import Video, Platform, VideoStatus
from schemas.video import VideoCreate, VideoUpdate, VideoListResponse, DashboardStats, PlatformBreakdown
from scrapers.base_scraper import BaseScraper, ScrapedVideo
from scrapers.mock_scraper import MockScraper

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Scraper registry — swap MockScraper for real scrapers per platform
# ---------------------------------------------------------------------------

def _build_scrapers() -> List[BaseScraper]:
    """
    Returns the active scraper for each platform.

    To plug in a real API:
      from scrapers.youtube_scraper import YouTubeScraper
      return [YouTubeScraper(api_key=settings.youtube_api_key), ...]
    """
    platforms = [
        Platform.YOUTUBE,
        Platform.TIKTOK,
        Platform.INSTAGRAM,
        Platform.TWITTER,
        Platform.TWITCH,
    ]
    return [MockScraper(p) for p in platforms]


# ---------------------------------------------------------------------------
# Service class
# ---------------------------------------------------------------------------

class VideoService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.scrapers = _build_scrapers()

    # ------------------------------------------------------------------
    # Scrape & persist
    # ------------------------------------------------------------------

    async def run_scrape_cycle(self) -> int:
        """
        Run all scrapers and upsert results. Returns total videos upserted.
        Called at startup and on a scheduler interval.
        """
        total = 0
        for scraper in self.scrapers:
            try:
                videos = await scraper.fetch_trending(limit=settings.max_videos_per_scrape)
                upserted = self._upsert_videos(videos)
                logger.info(
                    "Scraper[%s] upserted %d videos", scraper.platform.value, upserted
                )
                total += upserted
            except Exception:
                logger.exception("Scraper[%s] failed", scraper.platform.value)
        return total

    def _upsert_videos(self, scraped: List[ScrapedVideo]) -> int:
        """Insert new videos or update metrics on existing ones."""
        count = 0
        for sv in scraped:
            existing = (
                self.db.query(Video)
                .filter(Video.external_id == sv.external_id, Video.platform == sv.platform)
                .first()
            )
            if existing:
                self._refresh_metrics(existing, sv)
            else:
                video = self._create_from_scraped(sv)
                self.db.add(video)
                count += 1
        self.db.commit()
        return count

    def _create_from_scraped(self, sv: ScrapedVideo) -> Video:
        engagement = self._calc_engagement(sv.view_count, sv.like_count, sv.comment_count, sv.share_count)
        return Video(
            external_id=sv.external_id,
            platform=sv.platform,
            url=sv.url,
            title=sv.title,
            description=sv.description,
            thumbnail_url=sv.thumbnail_url,
            channel_name=sv.channel_name,
            channel_id=sv.channel_id,
            duration_seconds=sv.duration_seconds,
            tags=sv.tags,
            category=sv.category,
            view_count=sv.view_count,
            like_count=sv.like_count,
            comment_count=sv.comment_count,
            share_count=sv.share_count,
            favorite_count=sv.favorite_count,
            engagement_rate=engagement,
            velocity_score=self._calc_velocity(sv.view_count, sv.published_at),
            is_trending=sv.is_trending,
            is_featured=sv.is_featured,
            published_at=sv.published_at,
            scraped_at=datetime.utcnow(),
        )

    def _refresh_metrics(self, video: Video, sv: ScrapedVideo) -> None:
        """Update mutable metric columns on an existing video row."""
        video.view_count = sv.view_count
        video.like_count = sv.like_count
        video.comment_count = sv.comment_count
        video.share_count = sv.share_count
        video.favorite_count = sv.favorite_count
        video.engagement_rate = self._calc_engagement(
            sv.view_count, sv.like_count, sv.comment_count, sv.share_count
        )
        video.velocity_score = self._calc_velocity(sv.view_count, video.published_at)
        video.is_trending = sv.is_trending
        video.scraped_at = datetime.utcnow()

    # ------------------------------------------------------------------
    # Metric calculations
    # ------------------------------------------------------------------

    @staticmethod
    def _calc_engagement(views: int, likes: int, comments: int, shares: int) -> float:
        """Engagement rate as a percentage of views."""
        if views == 0:
            return 0.0
        return round((likes + comments + shares) / views * 100, 2)

    @staticmethod
    def _calc_velocity(views: int, published_at: Optional[datetime]) -> float:
        """
        Velocity = views per hour since publish, log-scaled to 0–100.

        A newly published video with rapid views scores near 100;
        an old video with slow growth scores near 0.
        """
        if not published_at or views == 0:
            return 0.0
        hours_live = max((datetime.utcnow() - published_at).total_seconds() / 3600, 1)
        raw = views / hours_live
        # Log scale so the score doesn't explode for viral videos
        score = min(math.log1p(raw) / math.log1p(1_000_000) * 100, 100)
        return round(score, 2)

    # ------------------------------------------------------------------
    # Query helpers for routers
    # ------------------------------------------------------------------

    def list_videos(
        self,
        page: int = 1,
        page_size: int = 20,
        platform: Optional[Platform] = None,
        sort_by: str = "velocity_score",
        order: str = "desc",
        search: Optional[str] = None,
    ) -> VideoListResponse:
        query = self.db.query(Video).filter(Video.status == VideoStatus.ACTIVE)

        if platform:
            query = query.filter(Video.platform == platform)
        if search:
            query = query.filter(Video.title.ilike(f"%{search}%"))

        total = query.count()

        sort_col = getattr(Video, sort_by, Video.velocity_score)
        query = query.order_by(desc(sort_col) if order == "desc" else asc(sort_col))
        videos = query.offset((page - 1) * page_size).limit(page_size).all()

        from schemas.video import VideoResponse
        return VideoListResponse(
            total=total,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total,
            videos=[VideoResponse.model_validate(v) for v in videos],
        )

    def get_video(self, video_id: int) -> Optional[Video]:
        return self.db.query(Video).filter(Video.id == video_id).first()

    def get_dashboard_stats(self) -> DashboardStats:
        active = self.db.query(Video).filter(Video.status == VideoStatus.ACTIVE)

        total_videos = active.count()
        agg = active.with_entities(
            func.sum(Video.view_count),
            func.avg(Video.engagement_rate),
            func.avg(Video.velocity_score),
            func.sum(Video.is_trending.cast(type_=func.count(Video.id).__class__)),
        ).first()

        total_views = int(agg[0] or 0)
        avg_engagement = round(float(agg[1] or 0), 2)
        avg_velocity = round(float(agg[2] or 0), 2)
        trending_count = active.filter(Video.is_trending == True).count()  # noqa: E712

        # Per-platform breakdown
        breakdown_rows = (
            active.with_entities(
                Video.platform,
                func.count(Video.id),
                func.sum(Video.view_count),
                func.avg(Video.engagement_rate),
            )
            .group_by(Video.platform)
            .all()
        )

        breakdown = [
            PlatformBreakdown(
                platform=row[0],
                video_count=int(row[1]),
                total_views=int(row[2] or 0),
                avg_engagement_rate=round(float(row[3] or 0), 2),
            )
            for row in breakdown_rows
        ]

        return DashboardStats(
            total_videos=total_videos,
            total_views=total_views,
            avg_engagement_rate=avg_engagement,
            avg_velocity_score=avg_velocity,
            trending_count=trending_count,
            platform_breakdown=breakdown,
        )

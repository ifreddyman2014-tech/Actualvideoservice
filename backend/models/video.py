"""
Video ORM model.

Columns map to metrics returned by scrapers. When a real platform API
replaces the mock scraper, populate the same fields — no schema changes needed.
"""

import enum
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    DateTime,
    Boolean,
    Enum as SAEnum,
    Text,
    Index,
)
from sqlalchemy.sql import func
from database import Base


class Platform(str, enum.Enum):
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"
    TWITCH = "twitch"


class VideoStatus(str, enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class Video(Base):
    __tablename__ = "videos"

    # --- Identity ---
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(255), nullable=False, comment="Platform-specific video ID")
    platform = Column(SAEnum(Platform), nullable=False)
    url = Column(String(2048), nullable=False)
    status = Column(SAEnum(VideoStatus), default=VideoStatus.ACTIVE, nullable=False)

    # --- Content ---
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    thumbnail_url = Column(String(2048), nullable=True)
    channel_name = Column(String(255), nullable=False)
    channel_id = Column(String(255), nullable=True)
    duration_seconds = Column(Integer, nullable=True, comment="Video length in seconds")
    tags = Column(Text, nullable=True, comment="Comma-separated list of tags")
    category = Column(String(100), nullable=True)

    # --- Engagement metrics (refreshed on each scrape) ---
    view_count = Column(Integer, default=0, nullable=False)
    like_count = Column(Integer, default=0, nullable=False)
    comment_count = Column(Integer, default=0, nullable=False)
    share_count = Column(Integer, default=0, nullable=False)
    favorite_count = Column(Integer, default=0, nullable=False)

    # --- Computed scores (updated by VideoService after scrape) ---
    engagement_rate = Column(Float, default=0.0, comment="(likes+comments+shares)/views * 100")
    velocity_score = Column(
        Float,
        default=0.0,
        comment="Rate of view growth over last 24 h. Higher = trending faster.",
    )

    # --- Flags ---
    is_trending = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)

    # --- Timestamps ---
    published_at = Column(DateTime, nullable=True, comment="When the video was posted on platform")
    scraped_at = Column(DateTime, default=func.now(), comment="Last time metrics were fetched")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # --- Indexes for common query patterns ---
    __table_args__ = (
        Index("ix_videos_platform_status", "platform", "status"),
        Index("ix_videos_velocity_score", "velocity_score"),
        Index("ix_videos_published_at", "published_at"),
    )

    def __repr__(self) -> str:
        return f"<Video id={self.id} platform={self.platform} title={self.title!r}>"

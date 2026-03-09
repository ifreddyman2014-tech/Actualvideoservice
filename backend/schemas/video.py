"""
Pydantic v2 schemas for request/response validation.

Separating schemas from ORM models keeps the API contract stable even
when the underlying database schema evolves.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, HttpUrl, Field, field_validator, ConfigDict
from models.video import Platform, VideoStatus


# ---------------------------------------------------------------------------
# Shared base — fields common to create, update, and response
# ---------------------------------------------------------------------------

class VideoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    channel_name: str = Field(..., min_length=1, max_length=255)
    channel_id: Optional[str] = None
    duration_seconds: Optional[int] = Field(None, ge=0)
    tags: Optional[str] = None  # Comma-separated
    category: Optional[str] = None
    platform: Platform
    url: str
    external_id: str


# ---------------------------------------------------------------------------
# Create / Update
# ---------------------------------------------------------------------------

class VideoCreate(VideoBase):
    view_count: int = Field(default=0, ge=0)
    like_count: int = Field(default=0, ge=0)
    comment_count: int = Field(default=0, ge=0)
    share_count: int = Field(default=0, ge=0)
    favorite_count: int = Field(default=0, ge=0)
    published_at: Optional[datetime] = None
    is_trending: bool = False
    is_featured: bool = False


class VideoUpdate(BaseModel):
    """Partial update — all fields optional."""
    title: Optional[str] = None
    description: Optional[str] = None
    view_count: Optional[int] = Field(None, ge=0)
    like_count: Optional[int] = Field(None, ge=0)
    comment_count: Optional[int] = Field(None, ge=0)
    share_count: Optional[int] = Field(None, ge=0)
    favorite_count: Optional[int] = Field(None, ge=0)
    status: Optional[VideoStatus] = None
    is_trending: Optional[bool] = None
    is_featured: Optional[bool] = None


# ---------------------------------------------------------------------------
# API Response
# ---------------------------------------------------------------------------

class VideoResponse(VideoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: VideoStatus
    view_count: int
    like_count: int
    comment_count: int
    share_count: int
    favorite_count: int
    engagement_rate: float
    velocity_score: float
    is_trending: bool
    is_featured: bool
    published_at: Optional[datetime]
    scraped_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    @field_validator("engagement_rate", "velocity_score", mode="before")
    @classmethod
    def round_floats(cls, v: float) -> float:
        return round(v, 2) if v is not None else 0.0


class VideoListResponse(BaseModel):
    """Paginated list wrapper."""
    total: int
    page: int
    page_size: int
    has_next: bool
    videos: List[VideoResponse]


# ---------------------------------------------------------------------------
# Dashboard / Analytics
# ---------------------------------------------------------------------------

class PlatformBreakdown(BaseModel):
    platform: Platform
    video_count: int
    total_views: int
    avg_engagement_rate: float


class DashboardStats(BaseModel):
    """Aggregate metrics shown in the dashboard header."""
    total_videos: int
    total_views: int
    avg_engagement_rate: float
    avg_velocity_score: float
    trending_count: int
    platform_breakdown: List[PlatformBreakdown]

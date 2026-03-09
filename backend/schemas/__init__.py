"""Pydantic schemas package."""
from schemas.video import (
    VideoCreate,
    VideoUpdate,
    VideoResponse,
    VideoListResponse,
    DashboardStats,
    PlatformBreakdown,
)

__all__ = [
    "VideoCreate",
    "VideoUpdate",
    "VideoResponse",
    "VideoListResponse",
    "DashboardStats",
    "PlatformBreakdown",
]

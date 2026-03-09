"""
Videos API router.
All endpoints are prefixed with /api/v1/videos by main.py.
"""

import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks, status
from sqlalchemy.orm import Session

from database import get_db
from models.video import Platform
from schemas.video import VideoListResponse, VideoResponse, DashboardStats
from services.video_service import VideoService

logger = logging.getLogger(__name__)
router = APIRouter()


def _get_service(db: Session = Depends(get_db)) -> VideoService:
    return VideoService(db)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@router.get("/stats", response_model=DashboardStats, summary="Aggregate dashboard stats")
def get_dashboard_stats(svc: VideoService = Depends(_get_service)) -> DashboardStats:
    return svc.get_dashboard_stats()


# ---------------------------------------------------------------------------
# Video listing
# ---------------------------------------------------------------------------

@router.get("", response_model=VideoListResponse, summary="List videos with filtering & pagination")
def list_videos(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    platform: Optional[Platform] = Query(default=None, description="Filter by platform"),
    sort_by: str = Query(
        default="velocity_score",
        pattern="^(velocity_score|view_count|engagement_rate|published_at|created_at)$",
    ),
    order: str = Query(default="desc", pattern="^(asc|desc)$"),
    search: Optional[str] = Query(default=None, max_length=200),
    svc: VideoService = Depends(_get_service),
) -> VideoListResponse:
    return svc.list_videos(
        page=page,
        page_size=page_size,
        platform=platform,
        sort_by=sort_by,
        order=order,
        search=search,
    )


# ---------------------------------------------------------------------------
# Single video
# ---------------------------------------------------------------------------

@router.get("/{video_id}", response_model=VideoResponse, summary="Get a single video by ID")
def get_video(video_id: int, svc: VideoService = Depends(_get_service)) -> VideoResponse:
    video = svc.get_video(video_id)
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    from schemas.video import VideoResponse as VR
    return VR.model_validate(video)


# ---------------------------------------------------------------------------
# Manual scrape trigger (useful during development)
# ---------------------------------------------------------------------------

@router.post(
    "/scrape",
    summary="Trigger an immediate scrape cycle (dev / admin use)",
    status_code=status.HTTP_202_ACCEPTED,
)
async def trigger_scrape(
    background_tasks: BackgroundTasks,
    svc: VideoService = Depends(_get_service),
) -> dict:
    async def _run() -> None:
        count = await svc.run_scrape_cycle()
        logger.info("Manual scrape complete — %d videos upserted", count)

    background_tasks.add_task(_run)
    return {"message": "Scrape cycle started in background."}

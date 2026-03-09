"""
ActualVideoService — FastAPI entry point.

Startup sequence
────────────────
1. Initialize the database (create tables if they don't exist).
2. Run an initial scrape cycle so the dashboard has data immediately.
3. Register the background scheduler for periodic scrapes.
4. Mount routers.

Running
───────
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import asyncio
import logging
import logging.config
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from database import init_db, SessionLocal
from routers import videos_router
from services.video_service import VideoService


# ---------------------------------------------------------------------------
# Structured logging configuration
# ---------------------------------------------------------------------------

LOGGING_CONFIG: dict = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "format": '{"time": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
        },
        "dev": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            "datefmt": "%H:%M:%S",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "dev" if settings.debug else "json",
        },
    },
    "root": {
        "level": "DEBUG" if settings.debug else "INFO",
        "handlers": ["console"],
    },
}

logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Background scrape scheduler
# ---------------------------------------------------------------------------

async def _scrape_loop() -> None:
    """Runs scrapes on a fixed interval after the initial one."""
    interval = settings.scrape_interval_minutes * 60
    while True:
        await asyncio.sleep(interval)
        logger.info("Scheduled scrape cycle starting…")
        async with asynccontextmanager(_db_session)() as db:
            svc = VideoService(db)
            count = await svc.run_scrape_cycle()
        logger.info("Scheduled scrape complete — %d videos upserted", count)


from contextlib import asynccontextmanager as _acm


def _db_session():
    """Thin context manager so the scheduler can get a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Application lifespan
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)

    # 1. Ensure tables exist
    init_db()

    # 2. Run the first scrape so the UI has data on first load
    logger.info("Running initial scrape cycle…")
    db = SessionLocal()
    try:
        svc = VideoService(db)
        count = await svc.run_scrape_cycle()
        logger.info("Initial scrape done — %d videos in database", count)
    finally:
        db.close()

    # 3. Start background scheduler
    task = asyncio.create_task(_scrape_loop())

    yield  # Application is running

    # 4. Clean up on shutdown
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    logger.info("%s shutting down.", settings.app_name)


# ---------------------------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Video analytics dashboard backend — tracks trending content across platforms.",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow the Next.js dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

app.include_router(videos_router, prefix="/api/v1/videos", tags=["videos"])


@app.get("/health", tags=["system"])
async def health_check() -> JSONResponse:
    return JSONResponse({"status": "ok", "version": settings.app_version})


@app.get("/", tags=["system"])
async def root() -> JSONResponse:
    return JSONResponse({
        "service": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
    })

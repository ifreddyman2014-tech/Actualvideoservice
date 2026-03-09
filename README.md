# ActualVideoService

A real-time video analytics dashboard that tracks trending content across YouTube, TikTok, Instagram, Twitter, and Twitch.

Mock scrapers run out of the box — the dashboard populates with data the moment both services start. Swap in real API clients by following the plug-in guide below.

---

## Architecture

```
Actualvideoservice/
├── backend/                  # FastAPI (Python)
│   ├── main.py               # App entry point, lifespan hooks, scheduler
│   ├── config.py             # Pydantic Settings (reads .env)
│   ├── database.py           # SQLAlchemy engine + session factory
│   ├── models/
│   │   └── video.py          # Video ORM model
│   ├── schemas/
│   │   └── video.py          # Pydantic v2 request/response schemas
│   ├── services/
│   │   └── video_service.py  # Business logic, scraper orchestration
│   ├── scrapers/
│   │   ├── base_scraper.py   # Abstract base class
│   │   └── mock_scraper.py   # Synthetic data (replace with real clients)
│   ├── routers/
│   │   └── videos.py         # REST API endpoints
│   └── migrations/
│       └── 001_initial.sql   # Raw SQL schema (for PostgreSQL / Flyway)
│
└── frontend/                 # Next.js 14 + TypeScript
    ├── app/
    │   ├── layout.tsx
    │   ├── page.tsx           # Dashboard page
    │   └── globals.css        # Tailwind base + CSS variables
    ├── components/
    │   ├── ui/                # Shadcn UI: Button, Card, Badge, DropdownMenu, Skeleton
    │   ├── DashboardHeader.tsx
    │   ├── StatsBar.tsx       # KPI cards (TrendingUp / Eye / Heart icons)
    │   ├── VideoCard.tsx      # Individual video tile
    │   ├── VideoGrid.tsx      # Paginated grid
    │   ├── PlatformBreakdownChart.tsx
    │   └── PlatformIcon.tsx
    ├── hooks/
    │   └── useVideos.ts       # SWR data hooks
    ├── lib/
    │   ├── api.ts             # Typed API client
    │   └── utils.ts           # cn(), formatNumber(), timeAgo(), …
    └── types/
        └── index.ts           # TypeScript mirror of Pydantic schemas
```

---

## Quick Start

### Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.11+ |
| Node.js | 18+ |
| npm / pnpm | 9+ |

---

### 1. Backend

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env               # Edit if needed (defaults work for dev)

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend will:
1. Create `videoservice.db` (SQLite) on first run.
2. Run an initial scrape cycle — all platforms load mock data immediately.
3. Schedule a scrape every 30 minutes.

**API docs:** http://localhost:8000/docs
**Health check:** http://localhost:8000/health

---

### 2. Frontend

```bash
cd frontend

# Install dependencies
npm install                        # or: pnpm install

# Configure environment
cp .env.local.example .env.local   # Defaults point to localhost:8000

# Start dev server
npm run dev
```

Open **http://localhost:3000** — the dashboard should be populated immediately.

---

### 3. Database

The backend uses SQLite by default (`backend/videoservice.db`).

**Switch to PostgreSQL** for production:

```bash
# In backend/.env
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/videoservice

# Apply the migration
psql -U user -d videoservice -f migrations/001_initial.sql
```

---

## Plugging in Real Scrapers

Each platform scraper follows the same interface (`BaseScraper`).

**Steps to add a real YouTube scraper:**

```python
# backend/scrapers/youtube_scraper.py
from scrapers.base_scraper import BaseScraper, ScrapedVideo
from models.video import Platform
import httpx

class YouTubeScraper(BaseScraper):
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    @property
    def platform(self) -> Platform:
        return Platform.YOUTUBE

    async def fetch_trending(self, limit: int = 20) -> list[ScrapedVideo]:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={"part": "snippet,statistics", "chart": "mostPopular",
                        "maxResults": limit, "key": self._api_key},
            )
            resp.raise_for_status()
            # Map resp.json()["items"] → List[ScrapedVideo]
            ...
```

Then in `services/video_service.py → _build_scrapers()`:

```python
from scrapers.youtube_scraper import YouTubeScraper

def _build_scrapers():
    return [
        YouTubeScraper(api_key=settings.youtube_api_key),
        MockScraper(Platform.TIKTOK),   # keep mock until TikTok is ready
        ...
    ]
```

---

## Available Scripts

| Location | Command | Description |
|----------|---------|-------------|
| backend  | `uvicorn main:app --reload` | Start API server |
| frontend | `npm run dev` | Start Next.js dev server |
| frontend | `npm run lint` | ESLint check |
| frontend | `npm run format` | Prettier format |
| frontend | `npm run build` | Production build |

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./videoservice.db` | Database connection string |
| `SCRAPE_INTERVAL_MINUTES` | `30` | Scrape schedule interval |
| `MAX_VIDEOS_PER_SCRAPE` | `50` | Max videos fetched per platform |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Allowed frontend origins |
| `YOUTUBE_API_KEY` | — | Real YouTube Data API key |
| `TIKTOK_API_KEY` | — | Real TikTok API key |

### Frontend (`frontend/.env.local`)

| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend base URL |
| `NEXT_PUBLIC_POLL_INTERVAL` | `30000` | SWR refresh interval (ms) |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Validation | Pydantic v2 |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Frontend framework | Next.js 14 (App Router) |
| Styling | Tailwind CSS |
| Components | Shadcn UI |
| Icons | Lucide React |
| Data fetching | SWR |
| Type safety | TypeScript (strict) |
| Linting | ESLint + Prettier |

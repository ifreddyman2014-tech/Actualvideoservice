-- =============================================================================
-- Migration 001 — Initial schema
-- =============================================================================
-- Run this if you prefer raw SQL migrations (e.g. with Flyway / Liquibase).
-- With SQLAlchemy's create_all() you do NOT need to run this manually;
-- it's provided for documentation and PostgreSQL production deployments.
-- =============================================================================

CREATE TABLE IF NOT EXISTS videos (
    id              SERIAL PRIMARY KEY,
    external_id     VARCHAR(255)    NOT NULL,
    platform        VARCHAR(50)     NOT NULL CHECK (platform IN ('youtube','tiktok','instagram','twitter','twitch')),
    url             VARCHAR(2048)   NOT NULL,
    status          VARCHAR(20)     NOT NULL DEFAULT 'active' CHECK (status IN ('active','archived','deleted')),

    -- Content
    title           VARCHAR(500)    NOT NULL,
    description     TEXT,
    thumbnail_url   VARCHAR(2048),
    channel_name    VARCHAR(255)    NOT NULL,
    channel_id      VARCHAR(255),
    duration_seconds INTEGER,
    tags            TEXT,
    category        VARCHAR(100),

    -- Engagement
    view_count      INTEGER         NOT NULL DEFAULT 0,
    like_count      INTEGER         NOT NULL DEFAULT 0,
    comment_count   INTEGER         NOT NULL DEFAULT 0,
    share_count     INTEGER         NOT NULL DEFAULT 0,
    favorite_count  INTEGER         NOT NULL DEFAULT 0,

    -- Computed scores
    engagement_rate DOUBLE PRECISION NOT NULL DEFAULT 0,
    velocity_score  DOUBLE PRECISION NOT NULL DEFAULT 0,

    -- Flags
    is_trending     BOOLEAN         NOT NULL DEFAULT FALSE,
    is_featured     BOOLEAN         NOT NULL DEFAULT FALSE,

    -- Timestamps
    published_at    TIMESTAMP WITH TIME ZONE,
    scraped_at      TIMESTAMP WITH TIME ZONE,
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS ix_videos_platform_status   ON videos (platform, status);
CREATE INDEX IF NOT EXISTS ix_videos_velocity_score     ON videos (velocity_score DESC);
CREATE INDEX IF NOT EXISTS ix_videos_published_at       ON videos (published_at DESC);
CREATE UNIQUE INDEX IF NOT EXISTS uq_videos_ext_platform ON videos (external_id, platform);

-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_videos_updated_at
    BEFORE UPDATE ON videos
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

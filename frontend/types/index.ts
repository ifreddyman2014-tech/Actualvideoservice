/**
 * TypeScript types — mirror the Pydantic schemas from the backend.
 * Update these when the backend API contract changes.
 */

export type Platform = 'youtube' | 'tiktok' | 'instagram' | 'twitter' | 'twitch';
export type VideoStatus = 'active' | 'archived' | 'deleted';

export interface Video {
  id: number;
  external_id: string;
  platform: Platform;
  url: string;
  status: VideoStatus;

  // Content
  title: string;
  description: string | null;
  thumbnail_url: string | null;
  channel_name: string;
  channel_id: string | null;
  duration_seconds: number | null;
  tags: string | null;
  category: string | null;

  // Metrics
  view_count: number;
  like_count: number;
  comment_count: number;
  share_count: number;
  favorite_count: number;
  engagement_rate: number;
  velocity_score: number;

  // Flags
  is_trending: boolean;
  is_featured: boolean;

  // Timestamps
  published_at: string | null;
  scraped_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface VideoListResponse {
  total: number;
  page: number;
  page_size: number;
  has_next: boolean;
  videos: Video[];
}

export interface PlatformBreakdown {
  platform: Platform;
  video_count: number;
  total_views: number;
  avg_engagement_rate: number;
}

export interface DashboardStats {
  total_videos: number;
  total_views: number;
  avg_engagement_rate: number;
  avg_velocity_score: number;
  trending_count: number;
  platform_breakdown: PlatformBreakdown[];
}

// Query params for the list endpoint
export interface VideoQueryParams {
  page?: number;
  page_size?: number;
  platform?: Platform | 'all';
  sort_by?: 'velocity_score' | 'view_count' | 'engagement_rate' | 'published_at' | 'created_at';
  order?: 'asc' | 'desc';
  search?: string;
}

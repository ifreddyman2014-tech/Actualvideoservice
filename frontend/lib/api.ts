/**
 * API client — thin wrapper around fetch that calls the FastAPI backend.
 *
 * All functions return typed responses. SWR hooks in hooks/useVideos.ts call
 * these fetchers; they can also be used server-side in Next.js route handlers.
 */

import type { DashboardStats, Video, VideoListResponse, VideoQueryParams } from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

/** Generic fetcher compatible with SWR. Throws on non-2xx responses. */
export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...init?.headers },
    ...init,
  });

  if (!res.ok) {
    const errorText = await res.text().catch(() => res.statusText);
    throw new Error(`API ${res.status}: ${errorText}`);
  }

  return res.json() as Promise<T>;
}

/** Build query string from VideoQueryParams, skipping undefined/null values. */
function buildQuery(params: VideoQueryParams): string {
  const q = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== 'all') q.set(k, String(v));
  });
  return q.toString() ? `?${q.toString()}` : '';
}

// ---------------------------------------------------------------------------
// Endpoint helpers
// ---------------------------------------------------------------------------

export const api = {
  /** GET /api/v1/videos/stats */
  getDashboardStats: (): Promise<DashboardStats> =>
    apiFetch<DashboardStats>('/api/v1/videos/stats'),

  /** GET /api/v1/videos */
  listVideos: (params: VideoQueryParams = {}): Promise<VideoListResponse> =>
    apiFetch<VideoListResponse>(`/api/v1/videos${buildQuery(params)}`),

  /** GET /api/v1/videos/:id */
  getVideo: (id: number): Promise<Video> => apiFetch<Video>(`/api/v1/videos/${id}`),

  /** POST /api/v1/videos/scrape — trigger an immediate scrape (dev) */
  triggerScrape: (): Promise<{ message: string }> =>
    apiFetch<{ message: string }>('/api/v1/videos/scrape', { method: 'POST' }),

  /** GET /health */
  healthCheck: (): Promise<{ status: string }> =>
    apiFetch<{ status: string }>('/health'),
};

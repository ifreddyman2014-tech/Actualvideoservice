/**
 * SWR-based data hooks for the video dashboard.
 *
 * SWR provides:
 * • Automatic revalidation on focus / reconnect
 * • Configurable polling interval (NEXT_PUBLIC_POLL_INTERVAL)
 * • Optimistic UI helpers
 * • Built-in deduplication
 */

import useSWR from 'swr';
import { api } from '@/lib/api';
import type { DashboardStats, VideoListResponse, VideoQueryParams } from '@/types';

const POLL_MS = Number(process.env.NEXT_PUBLIC_POLL_INTERVAL ?? 30_000);

// ---------------------------------------------------------------------------
// Dashboard stats
// ---------------------------------------------------------------------------

export function useDashboardStats() {
  const { data, error, isLoading, mutate } = useSWR<DashboardStats>(
    'dashboard-stats',
    () => api.getDashboardStats(),
    { refreshInterval: POLL_MS }
  );

  return { stats: data, error, isLoading, refresh: mutate };
}

// ---------------------------------------------------------------------------
// Video list (with query params)
// ---------------------------------------------------------------------------

export function useVideos(params: VideoQueryParams = {}) {
  // Stable key — changing params triggers a new fetch
  const key = ['videos', JSON.stringify(params)];

  const { data, error, isLoading, mutate } = useSWR<VideoListResponse>(
    key,
    () => api.listVideos(params),
    { refreshInterval: POLL_MS, keepPreviousData: true }
  );

  return {
    data,
    videos: data?.videos ?? [],
    total: data?.total ?? 0,
    hasNext: data?.has_next ?? false,
    error,
    isLoading,
    refresh: mutate,
  };
}

// ---------------------------------------------------------------------------
// Manual scrape trigger
// ---------------------------------------------------------------------------

export function useTriggerScrape() {
  const trigger = async (): Promise<void> => {
    try {
      await api.triggerScrape();
    } catch (err) {
      console.error('Scrape trigger failed:', err);
      throw err;
    }
  };

  return { trigger };
}

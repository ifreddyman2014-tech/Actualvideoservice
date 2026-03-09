/**
 * Dashboard page — the main entry point.
 *
 * Layout:
 *   [DashboardHeader]  — title + filters
 *   [StatsBar]         — 4 KPI cards (velocity, views, engagement, trending count)
 *   [PlatformBreakdownChart] + [VideoGrid]
 */

'use client';

import { useState, useCallback } from 'react';
import { DashboardHeader } from '@/components/DashboardHeader';
import { StatsBar } from '@/components/StatsBar';
import { VideoGrid } from '@/components/VideoGrid';
import { PlatformBreakdownChart } from '@/components/PlatformBreakdownChart';
import { useDashboardStats, useVideos } from '@/hooks/useVideos';
import type { VideoQueryParams } from '@/types';

const DEFAULT_PARAMS: VideoQueryParams = {
  page: 1,
  page_size: 12,
  sort_by: 'velocity_score',
  order: 'desc',
};

export default function DashboardPage() {
  const [params, setParams] = useState<VideoQueryParams>(DEFAULT_PARAMS);

  const { stats, isLoading: statsLoading } = useDashboardStats();
  const { videos, total, hasNext, isLoading, error, refresh } = useVideos(params);

  const handleParamsChange = useCallback((updates: Partial<VideoQueryParams>) => {
    setParams((prev) => ({ ...prev, ...updates }));
  }, []);

  const handlePageChange = useCallback((page: number) => {
    setParams((prev) => ({ ...prev, page }));
  }, []);

  return (
    <div className="min-h-screen bg-background">
      <div className="mx-auto max-w-screen-2xl space-y-6 px-4 py-8 md:px-8">
        {/* Header — filters + scrape button */}
        <DashboardHeader
          params={params}
          onParamsChange={handleParamsChange}
          onRefresh={refresh}
        />

        {/* KPI cards */}
        <StatsBar stats={stats} isLoading={statsLoading} />

        {/* Platform breakdown + video grid side-by-side on large screens */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-[280px_1fr]">
          {/* Sidebar: platform breakdown */}
          <aside className="space-y-4">
            <PlatformBreakdownChart
              breakdown={stats?.platform_breakdown ?? []}
              isLoading={statsLoading}
            />
          </aside>

          {/* Main: video grid */}
          <main>
            <VideoGrid
              videos={videos}
              isLoading={isLoading}
              error={error as Error | undefined}
              total={total}
              page={params.page ?? 1}
              pageSize={params.page_size ?? 12}
              hasNext={hasNext}
              onPageChange={handlePageChange}
            />
          </main>
        </div>
      </div>
    </div>
  );
}

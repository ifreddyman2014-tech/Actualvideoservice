/**
 * StatsBar — four summary metric cards at the top of the dashboard.
 * Icons: TrendingUp (velocity), Eye (views), Heart (engagement), Zap (trending count).
 */

'use client';

import { TrendingUp, Eye, Heart, Zap } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { formatNumber } from '@/lib/utils';
import type { DashboardStats } from '@/types';

interface StatsBarProps {
  stats: DashboardStats | undefined;
  isLoading: boolean;
}

interface StatCardProps {
  title: string;
  value: string;
  subtitle: string;
  icon: React.ReactNode;
  iconBg: string;
}

function StatCard({ title, value, subtitle, icon, iconBg }: StatCardProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">{title}</CardTitle>
        <div className={`rounded-md p-2 ${iconBg}`}>{icon}</div>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value}</div>
        <p className="mt-1 text-xs text-muted-foreground">{subtitle}</p>
      </CardContent>
    </Card>
  );
}

function StatCardSkeleton() {
  return (
    <Card>
      <CardHeader className="pb-2">
        <Skeleton className="h-4 w-24" />
      </CardHeader>
      <CardContent>
        <Skeleton className="mb-2 h-8 w-32" />
        <Skeleton className="h-3 w-20" />
      </CardContent>
    </Card>
  );
}

export function StatsBar({ stats, isLoading }: StatsBarProps) {
  if (isLoading || !stats) {
    return (
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <StatCardSkeleton key={i} />
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
      {/* Velocity score — TrendingUp icon as specified */}
      <StatCard
        title="Avg Velocity Score"
        value={stats.avg_velocity_score.toFixed(1)}
        subtitle="Views-per-hour growth index"
        icon={<TrendingUp className="h-4 w-4 text-green-600" />}
        iconBg="bg-green-100 dark:bg-green-900/30"
      />

      {/* Total views — Eye icon as specified */}
      <StatCard
        title="Total Views"
        value={formatNumber(stats.total_views)}
        subtitle={`Across ${stats.total_videos} videos`}
        icon={<Eye className="h-4 w-4 text-blue-600" />}
        iconBg="bg-blue-100 dark:bg-blue-900/30"
      />

      {/* Engagement rate — Heart icon as specified */}
      <StatCard
        title="Avg Engagement"
        value={`${stats.avg_engagement_rate.toFixed(2)}%`}
        subtitle="Likes + comments + shares / views"
        icon={<Heart className="h-4 w-4 text-rose-600" />}
        iconBg="bg-rose-100 dark:bg-rose-900/30"
      />

      {/* Trending count */}
      <StatCard
        title="Trending Now"
        value={String(stats.trending_count)}
        subtitle={`of ${stats.total_videos} tracked videos`}
        icon={<Zap className="h-4 w-4 text-amber-600" />}
        iconBg="bg-amber-100 dark:bg-amber-900/30"
      />
    </div>
  );
}

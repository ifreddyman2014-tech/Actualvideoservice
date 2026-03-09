/**
 * PlatformBreakdownChart — horizontal bar chart using pure CSS/Tailwind.
 * No external charting library needed; keeps the bundle lean.
 */

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { PlatformIcon } from '@/components/PlatformIcon';
import { formatNumber } from '@/lib/utils';
import { Skeleton } from '@/components/ui/skeleton';
import type { PlatformBreakdown } from '@/types';

interface PlatformBreakdownChartProps {
  breakdown: PlatformBreakdown[];
  isLoading: boolean;
}

const PLATFORM_BAR_COLOURS: Record<string, string> = {
  youtube: 'bg-red-500',
  tiktok: 'bg-pink-500',
  instagram: 'bg-purple-500',
  twitter: 'bg-sky-500',
  twitch: 'bg-violet-500',
};

export function PlatformBreakdownChart({ breakdown, isLoading }: PlatformBreakdownChartProps) {
  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <Skeleton className="h-5 w-40" />
        </CardHeader>
        <CardContent className="space-y-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-8 w-full" />
          ))}
        </CardContent>
      </Card>
    );
  }

  if (!breakdown.length) return null;

  const maxViews = Math.max(...breakdown.map((b) => b.total_views), 1);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Platform Breakdown</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {breakdown.map((item) => {
          const pct = (item.total_views / maxViews) * 100;
          const barColour = PLATFORM_BAR_COLOURS[item.platform] ?? 'bg-muted-foreground';

          return (
            <div key={item.platform} className="space-y-1.5">
              <div className="flex items-center justify-between text-sm">
                <span className="flex items-center gap-1.5 capitalize font-medium">
                  <PlatformIcon platform={item.platform} size={14} />
                  {item.platform}
                </span>
                <span className="text-muted-foreground text-xs">
                  {item.video_count} videos · {formatNumber(item.total_views)} views ·{' '}
                  {item.avg_engagement_rate.toFixed(2)}% eng.
                </span>
              </div>
              {/* CSS progress bar */}
              <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${barColour}`}
                  style={{ width: `${pct}%` }}
                />
              </div>
            </div>
          );
        })}
      </CardContent>
    </Card>
  );
}

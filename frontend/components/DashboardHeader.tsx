/**
 * DashboardHeader — title, search, filter dropdowns, and scrape trigger button.
 */

'use client';

import { useState } from 'react';
import { Search, SlidersHorizontal, RefreshCw, ChevronDown } from 'lucide-react';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { PlatformIcon } from '@/components/PlatformIcon';
import { useTriggerScrape } from '@/hooks/useVideos';
import type { Platform, VideoQueryParams } from '@/types';

const PLATFORMS: Array<{ value: Platform | 'all'; label: string }> = [
  { value: 'all', label: 'All Platforms' },
  { value: 'youtube', label: 'YouTube' },
  { value: 'tiktok', label: 'TikTok' },
  { value: 'instagram', label: 'Instagram' },
  { value: 'twitter', label: 'Twitter' },
  { value: 'twitch', label: 'Twitch' },
];

const SORT_OPTIONS: Array<{ value: VideoQueryParams['sort_by']; label: string }> = [
  { value: 'velocity_score', label: 'Velocity Score' },
  { value: 'view_count', label: 'Views' },
  { value: 'engagement_rate', label: 'Engagement Rate' },
  { value: 'published_at', label: 'Publish Date' },
];

interface DashboardHeaderProps {
  params: VideoQueryParams;
  onParamsChange: (p: Partial<VideoQueryParams>) => void;
  onRefresh: () => void;
}

export function DashboardHeader({ params, onParamsChange, onRefresh }: DashboardHeaderProps) {
  const [scraping, setScraping] = useState(false);
  const { trigger } = useTriggerScrape();

  const handleScrape = async () => {
    setScraping(true);
    try {
      await trigger();
      // Wait a moment then refresh so the new data is visible
      setTimeout(onRefresh, 1500);
    } finally {
      setScraping(false);
    }
  };

  const activePlatformLabel =
    PLATFORMS.find((p) => p.value === (params.platform ?? 'all'))?.label ?? 'All Platforms';
  const activeSortLabel =
    SORT_OPTIONS.find((s) => s.value === params.sort_by)?.label ?? 'Velocity Score';

  return (
    <div className="space-y-4">
      {/* Title row */}
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Video Analytics</h1>
          <p className="text-sm text-muted-foreground">
            Trending content across platforms — updated every 30 minutes
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={handleScrape}
          disabled={scraping}
          className="gap-2"
        >
          <RefreshCw className={`h-4 w-4 ${scraping ? 'animate-spin' : ''}`} />
          {scraping ? 'Scraping…' : 'Scrape Now'}
        </Button>
      </div>

      {/* Filter row */}
      <div className="flex flex-wrap items-center gap-2">
        {/* Search */}
        <div className="relative flex-1 min-w-[180px] max-w-xs">
          <Search className="absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <input
            type="search"
            placeholder="Search videos…"
            value={params.search ?? ''}
            onChange={(e) => onParamsChange({ search: e.target.value || undefined, page: 1 })}
            className="h-9 w-full rounded-md border border-input bg-background pl-8 pr-3 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          />
        </div>

        {/* Platform filter */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="outline" size="sm" className="gap-1">
              <SlidersHorizontal className="h-3.5 w-3.5" />
              {activePlatformLabel}
              <ChevronDown className="h-3.5 w-3.5 opacity-60" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="start">
            <DropdownMenuLabel>Platform</DropdownMenuLabel>
            <DropdownMenuSeparator />
            {PLATFORMS.map(({ value, label }) => (
              <DropdownMenuItem
                key={value}
                onClick={() => onParamsChange({ platform: value === 'all' ? undefined : value as Platform, page: 1 })}
                className="gap-2"
              >
                {value !== 'all' && <PlatformIcon platform={value as Platform} size={14} />}
                {label}
              </DropdownMenuItem>
            ))}
          </DropdownMenuContent>
        </DropdownMenu>

        {/* Sort */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="outline" size="sm" className="gap-1">
              Sort: {activeSortLabel}
              <ChevronDown className="h-3.5 w-3.5 opacity-60" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="start">
            <DropdownMenuLabel>Sort By</DropdownMenuLabel>
            <DropdownMenuSeparator />
            {SORT_OPTIONS.map(({ value, label }) => (
              <DropdownMenuItem
                key={value}
                onClick={() => onParamsChange({ sort_by: value, page: 1 })}
              >
                {label}
              </DropdownMenuItem>
            ))}
            <DropdownMenuSeparator />
            <DropdownMenuLabel>Order</DropdownMenuLabel>
            <DropdownMenuItem onClick={() => onParamsChange({ order: 'desc', page: 1 })}>
              Descending
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => onParamsChange({ order: 'asc', page: 1 })}>
              Ascending
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </div>
  );
}

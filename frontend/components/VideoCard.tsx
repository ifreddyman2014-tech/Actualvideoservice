/**
 * VideoCard — displays a single video with its metrics.
 *
 * Metrics shown (using Lucide icons):
 *   TrendingUp  → velocity_score  (how fast it's growing)
 *   Eye         → view_count      (total views)
 *   Heart       → engagement_rate (interactions / views %)
 */

import Image from 'next/image';
import { TrendingUp, Eye, Heart, Clock, ExternalLink } from 'lucide-react';
import { Card, CardContent, CardFooter } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { PlatformIcon } from '@/components/PlatformIcon';
import { formatNumber, formatDuration, timeAgo, velocityColor } from '@/lib/utils';
import type { Video } from '@/types';

interface VideoCardProps {
  video: Video;
}

export function VideoCard({ video }: VideoCardProps) {
  const vColor = velocityColor(video.velocity_score);

  return (
    <Card className="transition-card group flex flex-col overflow-hidden hover:shadow-md">
      {/* Thumbnail */}
      <div className="relative aspect-video w-full overflow-hidden bg-muted">
        {video.thumbnail_url ? (
          <Image
            src={video.thumbnail_url}
            alt={video.title}
            fill
            className="object-cover transition-transform duration-300 group-hover:scale-105"
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
          />
        ) : (
          <div className="flex h-full items-center justify-center">
            <PlatformIcon platform={video.platform} size={32} />
          </div>
        )}

        {/* Duration overlay */}
        {video.duration_seconds != null && (
          <span className="absolute bottom-2 right-2 rounded bg-black/70 px-1.5 py-0.5 text-xs text-white">
            {formatDuration(video.duration_seconds)}
          </span>
        )}

        {/* Trending / Featured badges */}
        <div className="absolute left-2 top-2 flex gap-1">
          {video.is_trending && <Badge variant="trending">Trending</Badge>}
          {video.is_featured && <Badge variant="featured">Featured</Badge>}
        </div>
      </div>

      {/* Content */}
      <CardContent className="flex flex-1 flex-col gap-2 p-4">
        {/* Platform + category */}
        <div className="flex items-center gap-2">
          <PlatformIcon platform={video.platform} size={14} />
          <Badge variant={video.platform} className="capitalize">
            {video.platform}
          </Badge>
          {video.category && (
            <span className="text-xs text-muted-foreground">{video.category}</span>
          )}
        </div>

        {/* Title */}
        <h3 className="line-clamp-2 text-sm font-semibold leading-snug" title={video.title}>
          {video.title}
        </h3>

        {/* Channel name */}
        <p className="text-xs text-muted-foreground">{video.channel_name}</p>

        {/* Metric row — TrendingUp / Eye / Heart */}
        <div className="mt-auto flex items-center gap-4 pt-2">
          {/* Velocity Score (TrendingUp) */}
          <span className={`flex items-center gap-1 text-xs font-medium ${vColor}`} title="Velocity score">
            <TrendingUp className="h-3.5 w-3.5" />
            {video.velocity_score.toFixed(1)}
          </span>

          {/* Views (Eye) */}
          <span className="flex items-center gap-1 text-xs text-muted-foreground" title="Total views">
            <Eye className="h-3.5 w-3.5" />
            {formatNumber(video.view_count)}
          </span>

          {/* Engagement rate (Heart) */}
          <span className="flex items-center gap-1 text-xs text-muted-foreground" title="Engagement rate">
            <Heart className="h-3.5 w-3.5" />
            {video.engagement_rate.toFixed(2)}%
          </span>
        </div>
      </CardContent>

      {/* Footer */}
      <CardFooter className="flex items-center justify-between border-t px-4 py-2">
        {video.published_at && (
          <span className="flex items-center gap-1 text-xs text-muted-foreground">
            <Clock className="h-3 w-3" />
            {timeAgo(video.published_at)}
          </span>
        )}
        <Button variant="ghost" size="sm" asChild className="ml-auto h-7 gap-1 px-2 text-xs">
          <a href={video.url} target="_blank" rel="noopener noreferrer">
            Watch <ExternalLink className="h-3 w-3" />
          </a>
        </Button>
      </CardFooter>
    </Card>
  );
}

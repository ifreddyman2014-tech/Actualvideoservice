/**
 * PlatformIcon — maps each platform to a Lucide icon + colour.
 * Lucide doesn't have official social media brand icons, so we use
 * semantic alternatives that convey the platform type.
 */

import { Youtube, Music2, Camera, Twitter, Tv2, type LucideProps } from 'lucide-react';
import type { Platform } from '@/types';

const PLATFORM_ICON_MAP: Record<Platform, React.ComponentType<LucideProps>> = {
  youtube: Youtube,
  tiktok: Music2,
  instagram: Camera,
  twitter: Twitter,
  twitch: Tv2,
};

const PLATFORM_COLOUR_MAP: Record<Platform, string> = {
  youtube: 'text-red-500',
  tiktok: 'text-pink-500',
  instagram: 'text-purple-500',
  twitter: 'text-sky-500',
  twitch: 'text-violet-500',
};

interface PlatformIconProps extends LucideProps {
  platform: Platform;
}

export function PlatformIcon({ platform, className = '', ...props }: PlatformIconProps) {
  const Icon = PLATFORM_ICON_MAP[platform] ?? Tv2;
  const colour = PLATFORM_COLOUR_MAP[platform] ?? 'text-muted-foreground';
  return <Icon className={`${colour} ${className}`} {...props} />;
}

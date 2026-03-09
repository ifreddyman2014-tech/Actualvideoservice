/**
 * Shadcn Badge — small status indicator pill.
 * https://ui.shadcn.com/docs/components/badge
 */

import * as React from 'react';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/lib/utils';

const badgeVariants = cva(
  'inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2',
  {
    variants: {
      variant: {
        default: 'border-transparent bg-primary text-primary-foreground hover:bg-primary/80',
        secondary:
          'border-transparent bg-secondary text-secondary-foreground hover:bg-secondary/80',
        destructive:
          'border-transparent bg-destructive text-destructive-foreground hover:bg-destructive/80',
        outline: 'text-foreground',
        // Custom variants for platforms
        youtube: 'border-transparent bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
        tiktok:
          'border-transparent bg-pink-100 text-pink-700 dark:bg-pink-900/30 dark:text-pink-400',
        instagram:
          'border-transparent bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400',
        twitter:
          'border-transparent bg-sky-100 text-sky-700 dark:bg-sky-900/30 dark:text-sky-400',
        twitch:
          'border-transparent bg-violet-100 text-violet-700 dark:bg-violet-900/30 dark:text-violet-400',
        trending:
          'border-transparent bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
        featured:
          'border-transparent bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
      },
    },
    defaultVariants: {
      variant: 'default',
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return <div className={cn(badgeVariants({ variant }), className)} {...props} />;
}

export { Badge, badgeVariants };

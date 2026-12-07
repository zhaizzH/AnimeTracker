import type { ReactNode } from 'react';
import { cn } from '@/lib/utils';

export function tagChipClass(selected: boolean, className?: string) {
  return cn(
    'rounded-full border px-3 py-1 text-xs',
    selected ? 'border-primary bg-primary text-primary-foreground' : 'hover:bg-accent',
    className,
  );
}

export function TagChip({
  children,
  selected = false,
  className,
  ...props
}: {
  children: ReactNode;
  selected?: boolean;
  className?: string;
} & React.ComponentProps<'button'>) {
  return (
    <button type="button" aria-pressed={selected} className={tagChipClass(selected, className)} {...props}>
      {children}
    </button>
  );
}

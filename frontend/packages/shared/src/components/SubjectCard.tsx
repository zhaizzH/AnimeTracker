import { useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import type { SubjectListItem } from '../types';

const TOKEN = {
  border: 'var(--border, #E5E5E5)',
  textTertiary: 'var(--muted-foreground, #A3A3A3)',
  text: 'var(--foreground, #0A0A0A)',
  textSecondary: 'var(--muted-foreground, #737373)',
} as const;

export const SUBJECT_COVER_TRANSITION_NAME = 'cover';

export interface SubjectCardTransition {

  prefetch?: (id: string) => void;

  canAnimate?: (id: string) => boolean;
}

interface Props { subject: SubjectListItem; transition?: SubjectCardTransition }

function browserCanAnimate(): boolean {
  if (typeof document === 'undefined') return false;
  const { startViewTransition } = document as Document & { startViewTransition?: unknown };
  if (typeof startViewTransition !== 'function') return false;
  if (typeof window.matchMedia !== 'function') return true;
  return !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

export function SubjectCard({ subject, transition }: Props) {
  const navigate = useNavigate();
  const coverRef = useRef<HTMLImageElement>(null);

  const meta = subject.score > 0
    ? `${subject.score.toFixed(1)} 分`
    : [subject.airDate && subject.airDate.slice(0, 4), subject.eps > 0 && `${subject.eps} 集`].filter(Boolean).join(' · ') || '暂无收录';

  const prefetch = () => transition?.prefetch?.(subject.id);

  const to = `/subject/${subject.id}`;

  const onClick = (event: React.MouseEvent<HTMLAnchorElement>) => {

    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (!browserCanAnimate() || transition?.canAnimate?.(subject.id) !== true) return;

    if (!coverRef.current) return;

    coverRef.current.style.viewTransitionName = SUBJECT_COVER_TRANSITION_NAME;
    event.preventDefault();
    navigate(to, { viewTransition: true, flushSync: true });
  };

  return (
    <Link
      to={to}
      style={{ display: 'block', color: 'inherit', textDecoration: 'none' }}
      onClick={onClick}
      onMouseEnter={prefetch}
      onFocus={prefetch}
    >
      <div style={{ aspectRatio: '3/4', borderRadius: 8, background: TOKEN.border, overflow: 'hidden' }}>
        {subject.image
          ? <img ref={coverRef} src={subject.image} alt={subject.nameCn ?? subject.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} loading="lazy" />
          : <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: TOKEN.textTertiary }}>暂无封面</div>}
      </div>
      <div style={{ fontSize: 14, lineHeight: '20px', marginTop: 6, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', color: TOKEN.text }}>{subject.nameCn ?? subject.name}</div>
      <div style={{ fontSize: 12, color: TOKEN.textSecondary }}>{meta}</div>
    </Link>
  );
}

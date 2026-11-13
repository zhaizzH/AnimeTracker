import { useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import type { SubjectListItem } from '../types';

// 本组件不依赖任何主题上下文，靠 CSS 变量跟随应用明暗切换。两端重建为 shadcn/Tailwind 后
// 统一使用 shadcn 令牌：foreground→正文、muted-foreground→次级/三级文字、border→占位底色；
// 字面量为兜底（与亮色主题一致）。CSS 变量在 React 内联样式里可正常求值并参与级联，
// 故 .dark 翻转时自动跟随。
const TOKEN = {
  border: 'var(--border, #E5E5E5)',
  textTertiary: 'var(--muted-foreground, #A3A3A3)',
  text: 'var(--foreground, #0A0A0A)',
  textSecondary: 'var(--muted-foreground, #737373)',
} as const;

/**
 * 列表封面 → 详情封面的共享元素名。列表侧只在被点击的那张卡片上临时挂这个名字，
 * 详情侧常驻；两边同名才成一趟视图过渡（浏览器要求同屏该名唯一）。
 */
export const SUBJECT_COVER_TRANSITION_NAME = 'cover';

/**
 * 卡片到详情页的过渡策略。shared 包不引 react-query / 具体页面路径，
 * 预取什么、缓存里有没有都由调用方注入。
 */
export interface SubjectCardTransition {
  /** hover / focus 时预取目标页 chunk 与数据。调用方需保证幂等。 */
  prefetch?: (id: string) => void;
  /** 点击瞬间判断是否具备做视图过渡的条件（如详情数据已在缓存）。 */
  canAnimate?: (id: string) => boolean;
}

interface Props { subject: SubjectListItem; transition?: SubjectCardTransition }

// 三条降级路径中的前两条。第三条（数据是否就绪）由调用方的 canAnimate 决定。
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
  // ponytail: 二级降级（airDate→年份、eps→集数），两者皆空兜底"暂无收录"
  const meta = subject.score > 0
    ? `${subject.score.toFixed(1)} 分`
    : [subject.airDate && subject.airDate.slice(0, 4), subject.eps > 0 && `${subject.eps} 集`].filter(Boolean).join(' · ') || '暂无收录';

  const prefetch = () => transition?.prefetch?.(subject.id);
  // 路由目标只算一次：Link 与手动 navigate 必须同源，否则改路由要改两处。
  const to = `/subject/${subject.id}`;

  const onClick = (event: React.MouseEvent<HTMLAnchorElement>) => {
    // 只接管普通左键单击：组合键与中键保留浏览器语义（新标签页 / 后台标签）
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (!browserCanAnimate() || transition?.canAnimate?.(subject.id) !== true) return;
    // 没有封面就没有共享元素，发过渡只会得到一次全页交叉淡入：直接走普通导航。
    if (!coverRef.current) return;
    // 先挂名字再导航：旧快照在这一刻抓，导航后本卡片卸载，名字随节点一起消失。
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

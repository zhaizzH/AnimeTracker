import { CalendarDays, ListVideo, Star, Tag, Trophy, type LucideIcon } from 'lucide-react';
import { formatDate } from '@shared';
import { FullWidthDivider } from '@/components/full-width-divider';
import { cn } from '@/lib/utils';

const SUBJECT_TYPE_LABEL: Record<number, string> = { 1: '书籍', 2: '动画', 3: '音乐', 4: '游戏', 6: '三次元' };

type InfoRow = { label: string; value: string | number; Icon: LucideIcon };

type Props = {
	rank: number;
	eps: number;
	airDate?: string | null;
	type: number;
	collectionTotal: number;
	className?: string;
};

export function SubjectInfoCards({ rank, eps, airDate, type, collectionTotal, className }: Props) {
	const rows: InfoRow[] = [
		{ label: '排名', value: rank > 0 ? rank : '—', Icon: Trophy },
		{ label: '集数', value: eps, Icon: ListVideo },
		{ label: '放送', value: formatDate(airDate), Icon: CalendarDays },
		{ label: '类型', value: SUBJECT_TYPE_LABEL[type] ?? `未知(${type})`, Icon: Tag },
		{ label: '收藏', value: collectionTotal, Icon: Star },
	];

	return (
		<div className={cn('relative', className)}>
			<FullWidthDivider contained position="top" />
			<dl className="grid gap-px overflow-hidden bg-border px-px sm:grid-cols-[repeat(auto-fit,minmax(9.5rem,1fr))]">
				{rows.map(({ label, value, Icon }) => (
					<div key={label} className="flex min-w-0 items-center gap-3 bg-background p-2 shadow-xs">
						<div
							aria-hidden="true"
							className="flex size-12 shrink-0 items-center justify-center rounded-lg bg-muted/50 [&_svg]:size-4 [&_svg]:text-muted-foreground"
						>
							<Icon />
						</div>
						<div className="flex min-w-0 flex-col gap-y-0.5">
							<dt className="font-heading text-sm">{label}</dt>
							<dd className="break-words text-muted-foreground text-xs">{String(value)}</dd>
						</div>
					</div>
				))}
			</dl>
			<FullWidthDivider contained position="bottom" />
		</div>
	);
}

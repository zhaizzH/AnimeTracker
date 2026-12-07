import { useEffect, useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useSearchParams } from 'react-router-dom';
import { SearchIcon, XIcon } from 'lucide-react';
import { subjectsApi, tagsApi } from '@shared';
import { TagChip } from '@/components/TagChip';
import { SubjectGrid } from '@/components/SubjectGrid';
import { Button } from '@shared/ui/button';
import { Input } from '@shared/ui/input';
import { InputGroup, InputGroupAddon, InputGroupButton, InputGroupInput } from '@shared/ui/input-group';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@shared/ui/select';

const SORTS = [
  { value: 'score', label: '评分' },
  { value: 'air_date', label: '播出日期' },
  { value: 'rank', label: '排名' },
  { value: 'collection_total', label: '收藏数' },
];
const WEEKDAYS = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
const ALL = '__all__';

const FILTER_KEYS = ['sort', 'order', 'year', 'weekday'] as const;
type FilterKey = (typeof FILTER_KEYS)[number];
const FILTER_DEFAULTS: Record<FilterKey, string | undefined> = { sort: 'score', order: 'desc', year: undefined, weekday: undefined };

function toNum(value: string | null): number | undefined {
  if (!value) return undefined;
  const n = Number(value);
  return Number.isFinite(n) ? n : undefined;
}

const TAG_LIMIT = 12;

export default function AnimeIndex() {
  const [params, setParams] = useSearchParams();
  const q = params.get('q') ?? '';

  const selectedTags = params.getAll('tag');
  const [keyword, setKeyword] = useState(q);

  useEffect(() => setKeyword(q), [q]);

  const sort = params.get('sort') ?? 'score';
  const order = params.get('order') === 'asc' ? 'asc' : 'desc';
  const year = toNum(params.get('year'));
  const weekday = toNum(params.get('weekday'));
  const page = Number(params.get('page') ?? 1);

  const { data: tags } = useQuery({ queryKey: ['tags'], queryFn: tagsApi.list });
  const { data: years } = useQuery({ queryKey: ['subjects', 'years'], queryFn: subjectsApi.years });

  const { data, isLoading } = useQuery({
    queryKey: ['subjects', 'search', q, sort, order, year, weekday, page, selectedTags],
    queryFn: () =>
      subjectsApi.search({
        q,
        page,
        size: 24,
        sort,
        order,
        year,
        weekday,
        tag: selectedTags.length ? selectedTags : undefined,
      }),
  });

  const nav = (patch: Partial<Record<FilterKey | 'q', string | undefined>> & { tags?: string[]; page?: number } = {}) => {
    const next = new URLSearchParams(params);
    const text = patch.q ?? q;
    if (text) next.set('q', text);
    else next.delete('q');
    if (patch.tags) {
      next.delete('tag');
      patch.tags.forEach((t) => next.append('tag', t));
    }
    let touchedFilter = false;
    FILTER_KEYS.forEach((key) => {
      if (!(key in patch)) return;
      touchedFilter = true;
      const value = patch[key];
      if (value == null || value === FILTER_DEFAULTS[key]) next.delete(key);
      else next.set(key, value);
    });

    const resetsPage = touchedFilter || patch.tags != null || patch.q != null;
    next.set('page', String(patch.page ?? (resetsPage ? 1 : page)));
    setParams(next);
  };

  const [tagsExpanded, setTagsExpanded] = useState(false);
  const [tagQuery, setTagQuery] = useState('');
  const searchingTags = tagQuery.trim().length > 0;
  const showTagSearch = (tags?.length ?? 0) > TAG_LIMIT;

  const visibleTags = useMemo(() => {
    if (!tags) return [];
    const kw = tagQuery.trim();

    const pinned = tags.filter((t) => selectedTags.includes(t.name));

    const rest = tags.filter((t) => !selectedTags.includes(t.name) && (!kw || t.name.includes(kw)));
    if (searchingTags || tagsExpanded) return [...pinned, ...rest];

    return [...pinned, ...rest.sort((a, b) => b.count - a.count).slice(0, TAG_LIMIT)];
  }, [tags, tagsExpanded, selectedTags, tagQuery, searchingTags]);

  const hiddenTagCount = searchingTags ? 0 : (tags?.length ?? 0) - visibleTags.length;

  const toggleTag = (name: string) => {
    const next = new Set(selectedTags);
    if (next.has(name)) next.delete(name);
    else next.add(name);
    nav({ tags: [...next] });
  };
  const reset = () => {
    setKeyword('');
    setParams({});
  };

  return (
    <div className="mx-auto w-full max-w-[1400px] p-6">
      <h1 className="mb-4 text-2xl font-semibold">番剧索引</h1>
      <div className="mb-5 flex flex-wrap gap-3 rounded-xl border bg-card p-4">
        <form
          className="flex gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            nav({ q: keyword });
          }}
        >
          <Input
            aria-label="关键词"
            placeholder="关键词"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            className="w-[200px]"
          />
          <Button type="submit" variant="outline">搜索</Button>
        </form>

        <Select value={year != null ? String(year) : ALL} onValueChange={(v) => nav({ year: v === ALL ? undefined : v })}>
          <SelectTrigger className="w-[110px]" aria-label="年份"><SelectValue placeholder="年份" /></SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>全部年份</SelectItem>
            {(years ?? []).map((y) => <SelectItem key={y} value={String(y)}>{y}</SelectItem>)}
          </SelectContent>
        </Select>

        <Select value={weekday != null ? String(weekday) : ALL} onValueChange={(v) => nav({ weekday: v === ALL ? undefined : v })}>
          <SelectTrigger className="w-[110px]" aria-label="播出星期"><SelectValue placeholder="播出星期" /></SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>全部星期</SelectItem>
            {WEEKDAYS.map((label, i) => <SelectItem key={i} value={String(i)}>{label}</SelectItem>)}
          </SelectContent>
        </Select>

        <Select value={sort} onValueChange={(v) => nav({ sort: v })}>
          <SelectTrigger className="w-[110px]" aria-label="排序"><SelectValue /></SelectTrigger>
          <SelectContent>
            {SORTS.map((s) => <SelectItem key={s.value} value={s.value}>{s.label}</SelectItem>)}
          </SelectContent>
        </Select>

        <Select value={order} onValueChange={(v) => nav({ order: v })}>
          <SelectTrigger className="w-[90px]" aria-label="方向"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="desc">降序</SelectItem>
            <SelectItem value="asc">升序</SelectItem>
          </SelectContent>
        </Select>

        <Button variant="outline" onClick={reset}>重置</Button>

        {}
        {tags && tags.length > 0 && (
          <div className="-mx-4 mt-4 w-full space-y-2 border-t px-4 pt-3">
            {showTagSearch && (
              <InputGroup className="w-full max-w-xs">
                <InputGroupAddon>
                  <SearchIcon />
                </InputGroupAddon>
                <InputGroupInput
                  value={tagQuery}
                  onChange={(e) => setTagQuery(e.target.value)}
                  placeholder="搜索标签…"
                  aria-label="搜索标签"
                />
                {searchingTags && (
                  <InputGroupAddon align="inline-end">
                    <InputGroupButton
                      size="icon-xs"
                      aria-label="清除标签搜索"
                      onClick={() => setTagQuery('')}
                    >
                      <XIcon />
                    </InputGroupButton>
                  </InputGroupAddon>
                )}
              </InputGroup>
            )}

            {}
            <div
              className="flex max-h-[7.5rem] flex-wrap items-start gap-2 overflow-y-auto"
              role="group"
              aria-label="标签筛选"
            >
              {visibleTags.map((t) => (
                <TagChip key={t.id} selected={selectedTags.includes(t.name)} onClick={() => toggleTag(t.name)}>
                  {t.name} ({t.count})
                </TagChip>
              ))}
              {!searchingTags && (tagsExpanded || hiddenTagCount > 0) && (
                <button
                  type="button"
                  aria-expanded={tagsExpanded}
                  className="rounded-full px-3 py-1 text-xs text-muted-foreground underline-offset-4 hover:underline"
                  onClick={() => setTagsExpanded((v) => !v)}
                >
                  {tagsExpanded ? '收起' : `展开全部 ${tags.length} 个标签`}
                </button>
              )}
              {searchingTags && visibleTags.length === 0 && (
                <p className="py-1 text-xs text-muted-foreground">没有匹配的标签</p>
              )}
            </div>
          </div>
        )}
      </div>

      <SubjectGrid
        items={data?.content ?? []}
        loading={isLoading}
        total={data?.total}
        page={data?.page}
        size={data?.size}
        onPageChange={(p) => nav({ page: p })}
      />
    </div>
  );
}

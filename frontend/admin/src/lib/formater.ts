
const INTEGER = new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 0 });

export function formatInteger(value: number) {
  return INTEGER.format(value);
}

export function formatChartAxisTick(isoDate: string, periodDays: number) {
  const date = new Date(`${isoDate}T12:00:00`);
  if (Number.isNaN(date.getTime())) return isoDate;
  return periodDays <= 7
    ? date.toLocaleDateString('zh-CN', { weekday: 'short' })
    : date.toLocaleDateString('zh-CN', { month: 'numeric', day: 'numeric' });
}

export function formatChartTooltipDate(isoDate: string) {
  const date = new Date(`${isoDate}T12:00:00`);
  if (Number.isNaN(date.getTime())) return isoDate;
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' });
}

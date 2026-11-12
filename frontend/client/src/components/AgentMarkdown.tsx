import type { ComponentPropsWithoutRef } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

function MarkdownTable({ children, ...props }: ComponentPropsWithoutRef<'table'>) {
  return (
    // 横向滚动容器需要可聚焦，键盘用户才能用方向键滚动表格；region 角色给读屏用户一个落点。
    // jsx-a11y 的 no-noninteractive-tabindex 看不到这条用例，故定点豁免。
    // eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex
    <div className="overflow-x-auto" role="region" aria-label="表格，可横向滚动" tabIndex={0}>
      <table {...props}>{children}</table>
    </div>
  );
}

export default function AgentMarkdown({ children }: { children: string }) {
  return (
    <div className="agent-markdown">
      <ReactMarkdown remarkPlugins={[remarkGfm]} components={{ table: MarkdownTable }}>
        {children}
      </ReactMarkdown>
    </div>
  );
}

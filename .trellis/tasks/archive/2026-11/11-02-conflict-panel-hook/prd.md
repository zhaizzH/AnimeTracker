# 409 冲突面板规则收进 shared hook

## Goal

把 409「同一会话已有 run 在跑」的三条规则从 client / admin 各一份收进 shared 的 `useConflictPanel`：`interruptBlocked` 推导、原文回填的触发条件、`canSubmit` 守卫。面板 JSX 与外观仍各端自持（ADR 0021）。

来源：架构评审候选 #3（[.trellis/tasks/archive/2026-11/11-02-architecture-review/prd.md](../../archive/2026-11/11-02-architecture-review/prd.md)）。评审把这条报成「18 行 JSX + 53 行重复」，grill 后修正为：**JSX 从未漂移，漂移在规则里**（admin 的 `submit` 少了 `ready`/`activeId` 守卫）。

## Requirements

共享单元只到规则层，不碰视觉：

| 规则 | 现状 | 之后 |
| --- | --- | --- |
| `interruptBlocked`（`capabilities` 缺失=不知道，不禁用；空数组才是禁止） | client `AgentChat.tsx:111`、admin `AgentChat.tsx:61` 各 1 行 | shared |
| 原文回填，但 `conflict.error` 存在时不回填 | 两端各 1 个 effect + 1 条注释（`client:92-98`、`admin:49-52`） | shared（`onRefill`） |
| interrupt 时清空输入框（原文已重发） | 两端各 2 行 | shared（`onClearInput`） |
| `canSubmit` 守卫 | client 严（`ready && activeId`）、admin 松 | shared，统一为 client 版 |
| 409 文案（标题 / 三按钮 / 无法打断 title） | 两端各一份 | shared（`CONFLICT_COPY`） |

### 接口

```ts
useConflictPanel({
  conflict: SendConflict | null;
  resolveConflict: (choice: ConflictChoice) => void;
  canSend: boolean;                      // 调用方合成 ready && activeId && !streaming
  onRefill: (text: string) => void;
  onClearInput?: () => void;             // 仅 interrupt 分支
}): {
  interruptBlocked: boolean;
  canSubmit: (hasText: boolean) => boolean;
  choose: (choice: ConflictChoice) => void;
}
```

放 `frontend/packages/shared/src/hooks/useConflictPanel.ts`，从 `index.ts` 导出。

## 测什么（接缝）

| 接缝 | 抓什么 | 漏什么 |
| --- | --- | --- |
| `useConflictPanel`（shared） | 三条规则的全部取值与触发条件；`capabilities=null` / `[]` / `['interrupt']` 三态；`error` 存在时不回填 | 不证明文案渲染出来、不证明按钮真的连上 |
| client `AgentChat.tsx` 接线 | 面板渲染 + 点「停止并发送」真的把原文回填并清空 | 不重复验规则 |
| admin `AgentChat.tsx` 接线 | 同上，且 admin 从此也受 `canSubmit` 守卫 | 同上 |

## Acceptance Criteria

- [x] `capabilities === null` → 按钮可用；`[]` → 按钮禁用且 `title` 提示；`['interrupt']` → 可用
- [x] `conflict.error` 从无到有时，不再触发 `onRefill`
- [x] 新一次冲突尝试（同一个 `text` 连续出现两次）各触发一次 `onRefill`
- [x] `choose('interrupt')` 调一次 `onClearInput` 与 `resolveConflict('interrupt')`；`wait` / `cancel` 不调 `onClearInput`
- [x] `canSend=false` 或有 hasText=false 时 `canSubmit` 为 false
- [x] 两端页面测试改为接线断言，删除重复的行为断言
- [x] ADR 0021 补「逻辑件不受本条约束」一段
- [x] `cd frontend && npm test && npm run typecheck && npm run build` 全绿

## 非目标

- 不动 `useAgentChat` 内部结构（评审候选 #2）
- 不改 `send()` 的静默建会话行为
- 不统一两端面板外观，不上提 `ui/*` 原语
- 不引入 `@source` 或任何 Tailwind 跨包配置

## 实施记录

- 红线顺序：`interruptBlocked` 三态 → `canSubmit` → `choose` → 回填触发条件（共 5 个 slice，13 条用例）。
- 回填判据从「`conflict` 引用变化 + 无 `error`」改成「`null → 有值` 才算新一次尝试」：原写法在用户点重试清掉 `error` 时会再回填一次，覆盖用户正在编辑的内容（`resolveConflict` 里 `setConflict({...current, error: undefined})` 就是这条路径）。
- 两端断言保留为**接线 + DOM** 断言（禁用态、`title` 挂在 span、回填真的进输入框）；规则推导由 shared 用例拥有，不再两边各验一遍。
- admin 新增一条「没有会话时不发」，覆盖 Q7 统一后的守卫。
- 变异验证（跑完即还原）：去掉 `conflict.error` 判据 → 「带着 error 首次出现的冲突不回填」红；`canSubmit` 去掉 `!conflict` → 「冲突面板未处理完时不能提交」红。
- 门禁：`shared` 105 / `client` 72 / `admin` 82 用例全绿，`typecheck`、`build` 通过。

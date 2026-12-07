# 0022 — `ui` 原语上提 shared，取代 0021 的「各端自持」

- **状态**：accepted
- **记录日期**：2026-11-23
- **取代**：[0021](./0021-shared-contract-visuals-vs-app-local-decorations.md)（该 ADR 的「`ui/*` 原语各端自持」一条作废；其「契约性视觉下沉 shared」与「纯逻辑件下沉」两条继续有效）
- **相关规范**：[frontend/component-guidelines.md](../frontend/component-guidelines.md)、[frontend/directory-structure.md](../frontend/directory-structure.md)

## 背景

ADR 0021 决策时的估算是：两端 `components/ui` 重复约 **94 行**，为这点体量引入共享依赖面不划算，因此定下「装饰件与 `ui` 原语层各端自持，允许逐字节重复」。

2026-11-23 实测，这个前提已经不成立：

| 指标 | 0021 写作时 | 2026-11-23 实测 |
|---|---|---|
| 两端同名 ui 文件 | 2 个（`empty`、`input-group`） | **20 个** |
| 重复体量（单侧） | ~94 行 | **1,824 行**（admin 侧 1,835 行） |
| 逐字节相同 | 未统计 | **13 个文件** |
| 已有静默漂移 | 无 | `label.tsx` 一端用原生 `<label>`、另一端用 radix `LabelPrimitive.Root` |

关键点：`label.tsx` 的漂移**不是风格差异**，是行为差异 —— 一端有 radix 的 `htmlFor` 关联与 disabled 传播，另一端没有。这正是 0021 在「代价与陷阱」里预告的后果（"同一处视觉 bug 可能在两端各修一次"），而且已经发生了却没人发现。

## 决策

`components/ui/*`（shadcn 派生原语）统一上提到 `packages/shared/src/ui/`，以 `@shared/ui/<name>` 深路径导入。两端不再保留同名副本。

配套的三条硬约束（缺一条就会静默失效）：

1. **两端 `src/index.css` 必须写 `@source "../../packages/shared/src";`**。Tailwind v4 不扫 workspace 包，漏掉这行不会报错，只是 shared 里的 utility class 全部不生成 —— 页面能渲染、组件能挂载、测试全绿，但样式整体丢光。
2. **`cn()` 及 `clsx` / `tailwind-merge` 归 shared**：`packages/shared/src/lib/utils.ts`。
3. **shared 必须声明自己用到的运行时依赖**（`radix-ui`、`class-variance-authority`、`lucide-react`、`clsx`、`tailwind-merge`），不能靠消费应用"碰巧"装了。

仍留在各端本地的只有两类：只被单端使用且带端内依赖的原语（admin 的 `chart.tsx` 依赖 `recharts`、`sidebar.tsx` 依赖 `@/hooks/use-mobile`、`sheet.tsx` 被 sidebar 独占），以及纯装饰件（`auth-divider`、`floating-paths`、`TagChip`）。

## 备选方案

1. **保留 0021，继续各端自持。** 未采纳 —— 前提（94 行）已被实测推翻，且已经产生了未被发现的行为漂移。
2. **只搬 13 个逐字节相同的，7 个有差异的留在两端。** 未采纳 —— 真正有 bug 的恰恰是那 7 个里的 `label.tsx`。留下它等于保留缺陷，且会让"哪些该上提"变成每次都要重新判断的问题。
3. **上提全部 20 个 + `collapsible`。** 采纳 —— 判据从"是否相同"变成"是否被两端消费的 shadcn 原语"，可机械执行。

## 后果

**正面**

- 净删 **1,866 行**（两端各删 20 个重复文件共 3,859 行，改写 import +119 行，新建 shared 21 个文件共 1,874 行）。
- `label.tsx` 的行为漂移被消除，两端统一到 radix 实现。
- 新增原语只需改一处。

**代价与陷阱**

- **`@source` 是单点故障**：漏写则样式全丢且无任何报错。验证方法（本轮实测有效）：把 shared 独有 utility（如 `peer-disabled:opacity-50`、`aria-invalid:border-destructive`）写进一个元素，在真实浏览器里查 `document.styleSheets` 是否含对应规则；或直接对比 `vite build` 产物 CSS 字节数（本仓 client 侧：有 `@source` 为 89,736 字节，去掉为 53,429 字节）。
- 两端原语被锁在同一版本，任一端的定制会牵动另一端。这正是 0021 想避免的，接受它作为换取无漂移的成本。
- 迁移时以 **admin 侧版本为基准**（`forwardRef` 是超集）。client 侧 `button.tsx` 等若今后需要再定制，应改 shared，不要再建本地副本。
- jsdom 测试看不见样式问题（本轮 `npm test` 313 个测试全绿，但它们对 CSS 完全无感）。样式回归只能靠真实浏览器验。

## 验证记录（2026-11-23）

- `npm run typecheck` / `npm run lint` 干净；`npm test` 313 passed（与迁移前基线一致）。
- 真实浏览器（CDP）：`/login` 造 `inline-flex h-9 rounded-md bg-primary text-primary-foreground` 元素，computed 为 `display: inline-flex`、`border-radius: 8px`、`height: 36px`、`background-color: oklch(0.205 0 0)`；两端同样成立。
- 变异测试：删掉 `@source` 后 `peer-disabled` / `aria-invalid` 规则从 CSS 中完全消失，断言失败 —— 证明验证方法能杀死变异，不是恒真。
- `node scripts/e2e/nav-smoke.mjs` PASS。

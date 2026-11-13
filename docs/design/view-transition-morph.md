# 列表封面 → 详情封面 morph 动效方案

> 状态：已实施（commit 0a4b92e5，两轴审查后的修正见 §8）。本文档是唯一事实源；
> 实施与本文档不一致的地方，以 §8「实施后的偏差」为准。

## 1. 范围

**只做一件事**：点击列表卡片时，封面图从卡片位置"位移 + 缩放"到详情页侧栏位置，而非普通跳转或淡入淡出。

**不做**：全站 cross-fade、其他页面间过渡、自定义缓动曲线。

生效入口（共用同一个 `SubjectCard` 组件）：

- `client/src/pages/Home.tsx` — 首页推荐列表
- `client/src/pages/AnimeIndex.tsx` — 索引列表
- `client/src/pages/MyCollections.tsx` — 我的收藏
- `client/src/pages/Schedule.tsx` — 每周放映表

首页 hero 轮播图（`Home.tsx:67`）**不纳入**：hero 是 `aspect-[16/9]` 宽图，详情封面是 `aspect-[3/4]` 竖图，比例不同，morph 会变形。

## 2. 技术选型

| 决策 | 选择 | 理由 |
|------|------|------|
| 动效机制 | React Router `viewTransition` + 显式 `flushSync` | 路由库对齐导航提交与截图时机；POP（浏览器后退）自动继承过渡（`chunk-62JRHF6Z.mjs:1767`） |
| `flushSync` 路径 | 显式传入 | 默认 `startTransition` 路径截图时机不受控，可能截到骨架屏；`flushSync` 强制同步渲染，截图时机确定 |
| 预取 | chunk 手动 `import()` + `queryClient.prefetchQuery` | React Router 的 `<Link prefetch>` 在 data 模式下也抛错：它走 `PrefetchPageLinks → useFrameworkContext`，只在 framework 模式（`HydratedRouter`）下存在，本项目是 `createBrowserRouter` + `RouterProvider`，没有 `FrameworkContext` |
| 共享元素 name | 点击时动态设置，仅被点的那张卡片 | 同屏 24 张卡片，常驻 name 会建 24 个伪元素树；浏览器要求同屏 name 唯一 |
| CSS 定制 | 不定制，用浏览器默认 `::view-transition-group` 行为 | 默认就是位移 + 缩放，满足需求 |
| 图片预取 | 不做 | 列表页 `<img>` 与详情页 `<img>` 同 URL，浏览器缓存复用 |

## 3. 三条降级路径

以下条件**全部满足**才启用过渡，任一不满足则普通导航：

```
1. window.matchMedia('(prefers-reduced-motion: reduce)').matches === false
2. typeof document.startViewTransition === 'function'
3. queryClient.getQueryData(['subject', id]) !== undefined
```

第 3 条是 `flushSync` 的安全阀：数据不在缓存时，`flushSync` 会把骨架屏同步渲染进过渡，导致动画卡住。跳过即可。

## 4. 实施步骤

### 4.1 `SubjectCard` 组件改造

文件：`packages/shared/src/components/SubjectCard.tsx`

改造点：

1. **策略 prop**：`transition?: SubjectCardTransition`，形状为 `{ prefetch?(id), canAnimate?(id) }`。shared 包不引 `react-query`，预取什么、缓存里有没有都由 client 侧注入。
2. **chunk 与数据预取**：`onMouseEnter` / `onFocus` 调 `transition.prefetch(id)`（client 实现在 `client/src/hooks/use-subject-card-transition.ts`）。
3. **动态 name**：点击时给被点卡片的 `<img>` 设 `viewTransitionName = SUBJECT_COVER_TRANSITION_NAME`，其余卡片不设。
4. **导航**：通过三条降级路径并按普通左键单击时，`preventDefault()` 后 `navigate(to, { viewTransition: true, flushSync: true })`。

原始改造点：

1. **chunk 预取**：`onMouseEnter` / `onFocus` 时触发 `import('@/pages/SubjectDetail')`（client 侧路径，shared 组件通过 prop 接收预取回调，避免 shared 直接依赖 client 路径）。
2. **数据预取**：同一事件里调 `queryClient.prefetchQuery({ queryKey: ['subject', subject.id], queryFn: () => subjectsApi.detail(subject.id) })`。
3. **动态 name**：`onClick` 时给被点卡片的 `<img>` 设置 `style.viewTransitionName = 'cover'`，其余卡片不设置。
4. **导航选项**：`<Link>` 或 `navigate()` 传入 `viewTransition: true, flushSync: true`，但仅在三条降级路径全部通过时。

`SubjectCard` 没有 `QueryClient` 上下文，需要新增 prop：

```ts
interface Props {
  subject: SubjectListItem;
  onPrefetch?: (id: number | string) => void;  // client 侧注入 prefetchQuery
}
```

client 侧在 `SubjectGrid`（`client/src/components/SubjectGrid.tsx:39`）渲染 `SubjectCard` 时注入整个 `transition` 策略。

### 4.2 详情页封面改造

文件：`client/src/pages/SubjectDetail.tsx:45`

给封面 `<img>` 加 `style={{ viewTransitionName: 'cover' }}`。

注意：详情页只在数据就绪后渲染封面（`isLoading` 时是骨架），所以 name 只在有图时存在，与卡片侧的动态 name 形成配对。

### 4.3 降级守卫

前两条在 `SubjectCard.browserCanAnimate()`（浏览器能力 + 动效偏好），第三条由 client 注入的 `transition.canAnimate` 提供（缓存判据）。三条全过才发过渡：

```ts
const shouldTransition =
  !window.matchMedia('(prefers-reduced-motion: reduce)').matches &&
  typeof document.startViewTransition === 'function' &&
  queryClient.getQueryData(['subject', subject.id]) !== undefined;
```

`shouldTransition` 为 false 时，`navigate(to)` 不带 `viewTransition` / `flushSync` 选项。

### 4.4 jsdom 测试兼容

`document.startViewTransition` 在 jsdom 中不存在，降级路径第 2 条天然命中，现有测试（`anime-index.tag-url.test.tsx` 等）无需 mock，直接走普通导航。

## 5. 验收

### 5.1 视觉验收（人工）

同一台机器、同一路径（索引页 → 点击卡片 → 详情页），有/无动效各录一次 500ms 窗口：

- **有动效**：封面从卡片位置连续移动并缩放到详情侧栏位置，无跳变、无淡入淡出。
- **无动效**（降级路径）：普通跳转，无动画。

### 5.2 回归防线（自动化）

新建 `scripts/e2e/view-transition-smoke.mjs`（独立于现有 `nav-smoke.mjs`）：

1. 启动 `:5173`（需真实浏览器，jsdom 不支持 `startViewTransition`）。
2. 导航到索引页，等待卡片渲染。
3. 点击一张卡片，在过渡进行中断言 `document.getAnimations().length > 0`。
4. 断言过渡结束后 URL 为 `/subject/:id`。

脚本已接入 `ci.yml` 的 `e2e-browser` job（`CI_STRICT=1`，跳过视为失败）。
脚本显式用 `Emulation.setEmulatedMedia` 指定 `prefers-reduced-motion`：`--headless=new` 的 Chrome 默认报 `reduce`，靠环境默认值会让正向场景假红。

## 6. 风险与已知限制

| 风险 | 影响 | 缓解 |
|------|------|------|
| `viewTransition` 在 React Router 7.18.2 已标 deprecated | 未来升级需迁移到 React 19.3 `<ViewTransition>` | 接受；当前版本功能完整，迁移路径明确 |
| `flushSync` 同步渲染阻塞主线程 | 数据在缓存时 <16ms 无感知；不在缓存时已被降级路径拦截 | 降级路径第 3 条 |
| 无 hover 直接点击（触屏） | 预取不生效，数据不在缓存，降级为普通导航 | 预期行为，不是 bug |
| 同屏多卡片 name 冲突 | 动态设置仅作用于被点卡片，其余无 name | 设计已规避 |

## 7. 工作量估算

| 步骤 | 预估 |
|------|------|
| `SubjectCard` 改造（prop + 动态 name + 降级守卫） | 30 分钟 |
| `SubjectGrid` 注入 `onPrefetch` | 10 分钟 |
| 详情页封面加 name | 5 分钟 |
| CDP 冒烟脚本 | 30 分钟 |
| 录屏验收 | 15 分钟 |
| **合计** | **约 1.5 小时** |

## 8. 实施后的偏差（两轴审查结论）

| 偏差 | 原因 | 落点 |
|------|------|------|
| prop 从 `onPrefetch` 改为 `transition: { prefetch, canAnimate }` | 规格 §4.1 要求 shared 不碰 QueryClient，§4.3 又要求缓存判据：把判据也做成注入项，两处才自洽 | `SubjectCard.tsx:26-33`、`use-subject-card-transition.ts` |
| 新增「无封面不发过渡」守卫 | 没有封面就没有共享元素，发过渡只会得到一次全页交叉淡入，与 §1「不做全站 cross-fade」冲突 | `SubjectCard.tsx:58` |
| 新增修饰键/中键不接管 | `preventDefault` 会吃掉浏览器「新标签页打开」语义 | `SubjectCard.tsx:55` |
| `staleTime: 30_000` | 预取数据要活到用户点下去，默认 0 会让 30 秒后的点击重新变骨架 | `use-subject-card-transition.ts:22` |
| 导出 `SUBJECT_COVER_TRANSITION_NAME` | 列表与详情两侧必须同名，硬写字面量两处会漂 | `packages/shared/src/index.ts:8` |
| 冒烟脚本改用 `_cdp.mjs` 的 `skip()` | 本地 `skipResult()` 恒 `exit 0`，`CI_STRICT=1` 下会把跳过伪装成通过 | `view-transition-smoke.mjs` |
| 冒烟脚本接入 CI | 规格 §5.2 称其为回归防线；不接 CI 就是永不运行的守卫 | `.github/workflows/ci.yml` `e2e-browser` |

未覆盖：「导航是否真的进了 `startViewTransition`」只有真引擎冒烟能验。jsdom 里要复现数据路由的过渡时序，等于测路由库内部，违反「测试只测本项目行为」。改动 `navigate(..., { viewTransition, flushSync })` 后，单测全绿、只有冒烟会红——这是有意的分层，不是缺口。

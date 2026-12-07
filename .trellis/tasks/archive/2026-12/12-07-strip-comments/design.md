# 设计：注释删除的技术边界

## 问题

「删注释」看似机械，实测有三类会改行为或误删代码：

1. **注释是运行时数据** —— `@tool` 的 docstring 进 LLM 的 tool schema；`__doc__` 进 `argparse` 帮助。
2. **注释是工具指令** —— `# noqa`、`// eslint-disable-*`。
3. **注释标记出现在字符串字面量里** —— 正则删除会从这里开始吃，吞掉真代码。

## D1 · 删除工具：字符串感知状态机，不用正则

### 决策

Java 用一个逐字符扫描的状态机：遇 `"` 进入字符串态（处理 `\\` 转义），字符串内的一切不判定；字符串外遇 `/*` 跳到对应 `*/`，遇 `//` 跳到行尾。删除时用等量换行替换，保持行号不变，便于 diff 与验证。

### 为什么不选正则

实测：朴素 `/\*.*?\*/` 在 `backend/business/app/src/main/java/top/zhaizz/app/config/SecurityConfig.java` 上删掉 45 行真代码。原因是该文件第 76 行有 `"/api/client/auth/register"` 等字符串，而 `"/actuator/health/**"` 这个字符串含 `/**`，正则从字符串内部起吃，一路吃到下一个 `*/`，把 `.requestMatchers(...).permitAll()` 整块吞掉。

状态机在同一文件上的结果：行数 119 → 119（换行保留），`.requestMatchers` 与 `permitAll` 均在，全部 256 个文件括号失衡数为 0。

### 为什么不选 AST

AST 能做的状态机都做了（字符串感知、精确边界）。代价是引入 `javac` 依赖或第三方解析器，而收益仅为「更严格」。仓库 spec 也已写明：「注释编辑必须以语法树定位或逐处核对，不能用跨行正则」—— 状态机满足后半句。

### Python 侧

用 `ast` 遍历删除 docstring 节点（它是语句，删了不影响语法），用 `tokenize` 定位 `#` 注释 —— 两者都是标准库，无新依赖。`# noqa` 与 `# type:` 按正则前缀白名单保留。

### TS 侧

注释量小（396 行）、无字符串边界歧义风险低的场景仍需注意模板字符串。用 TypeScript 编译器 API 太重，改用「逐字符扫描 + 反引号/引号状态」的同一套状态机。

## D2 · 保留清单与判据

| 类别 | 判据 | 数量 | 删了会怎样 |
|---|---|---|---|
| `@tool` docstring | 函数被 `@tool` 装饰 | 18 | `ValueError`，程序起不来 |
| `# noqa` | 行内含 `# noqa` | 59 | ruff 报错，pre-commit 拦 |
| `eslint-disable` | 行内含 `eslint-disable` | 3 | eslint 报错 |
| 模块 `__doc__` 被 argparse 用 | 模块内有 `description=__doc__` | 2 | `--help` 变空 |
| 语法指令 | `"use client"` 等 | 少量 | 行为改变 |

判据是**可机械判定的**，不依赖「这条注释有没有价值」的主观判断 —— 这是它与「按质量删」的区别。用户选择全删而非按质量删，正是为了避免主观判断。

## D3 · 规范反转的形状

删掉规范而不留痕迹，会让后来的 agent 以为「这个仓库从来不讲 Javadoc」。因此：

1. `quality-guidelines.md` 的 Javadoc 整节删除。该节约 190 行，含覆盖范围表、密度表、检查表、以及一段「检查器已退役但规范仍有效」的 Warning —— 这段 Warning 本身就是规范腐化的证据。
2. `backend/index.md` 的 2 处、`guides/cross-layer-thinking-guide.md` 的 1 处、`backend/business/README.md` 的 1 处引用同步清理。
3. ADR 0023 记录「为什么删」：不是为了省行数，是因为比起「注释与实现漂移」的风险，「没有注释」更可预测。

## D4 · 防回归守卫

pre-commit 增加一段：暂存的 `.java` 文件若含 `/**`，拒绝提交并提示 ADR 0023。

选择 pre-commit 而非 CI：本仓库已有「新增规则要等 CI 才红」的失效模式记录（pre-commit 脚本注释里写了两次），本地拦住的成本远低于 CI。

## D5 · 悬空引用处理

两处 spec 引用代码注释作为权威来源：

- `adr/0011` 写「代码注释明确『部分失败或整体失败的响应绝不能静默回退』」→ 改为直接陈述该约束，不指向注释。
- `backend/agent-ui-actions.md` 写「落实该文件注释里已写的『以 URL 为唯一来源』原则」→ 改为「以 URL 为唯一来源（本任务确立的原则）」。

`check-doc-facts.mjs` 查不出这类悬空（它只查路径与数字），所以必须人工列清单。

## 风险与回滚

| 风险 | 缓解 |
|---|---|
| 状态机在某个文件的字符串边界判断错误 | 全仓括号失衡检查（已跑，0 个）+ `mvn test` |
| Python ast 删除 docstring 误删数据字符串 | `ast` 区分「docstring 节点」与「普通 Constant」（已实测：1031 docstring / 79 多行数据字符串可分） |
| 5000 行 pre-commit 上限 | 分 3 次提交 |
| 删完发现某处注释是唯一的知识来源 | 逐模块提交，每次提交后可单独回滚 |

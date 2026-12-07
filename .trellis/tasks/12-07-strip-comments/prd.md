# 删除全仓注释与 Javadoc，反转 Javadoc 规范

## Goal

把仓库里**纯解释性注释**全部删除，只保留运行时必需的五类。同时把 `quality-guidelines.md` 的 Javadoc 强制规范整节删除，并加一条 pre-commit 守卫防止注释重新长回来。

不改任何行为。删注释理论上不影响运行，但本仓库有多个注释是运行时数据（见下），必须精确区分。

## 背景与实测（2026-12-07 跑过的数字）

| 对象 | 总量 | 说明 |
|---|---|---|
| Java 注释行 | **12,564** | 99.6% 是 `/** */` 块注释；`//` 仅 43 行 |
| ├ 类型声明 Javadoc | 188 块 / 682 行 | |
| ├ 方法 Javadoc | 1,773 块 / 9,309 行 | 最大头 |
| ├ 字段 Javadoc | 795 块 / 1,898 行 | |
| └ 其他（内部类/构造器/Builder） | 853 块 / 3,844 行 | |
| Python docstring | 1,031 个节点 / 约 4,516 行 | 152 个是模块级 |
| Python `#` 注释 | 764 行 | |
| TS/TSX 注释 | 396 行 | |

按模块可删行数（pre-commit 上限 5000）：

| 模块 | 行数 |
|---|---|
| pojo | 7,804（超限，需拆） |
| client | 2,535 |
| 其余 7 模块 | 2,225 |

## Requirements

- R1 删除 Java 全部 Javadoc 与 `//` 注释，以下五类除外（见 R2）。
- R2 保留运行时必需的五类，**不得删除**：
  1. `@tool` 装饰函数的 docstring —— 已实证删了抛 `ValueError: Function must have a docstring`，且承载参数语义（18 个工具）。
  2. Python `# noqa:` —— 59 处，是 ruff 指令。
  3. TS `// eslint-disable-*` 与 `/* eslint-disable ... */` —— 3 处，是 eslint 指令。
  4. `argparse(description=__doc__)` 依赖的模块级 docstring —— 2 处（`jobs/indexer/shadow_eval.py`、`tests/evals/generate_golden_cases.py`）。
  5. 现有文件头 license/shebang/`"use client"` 等语法必需指令。
- R3 Python 与 TS 注释按同一判据删除（用户已确认「全删」）。
- R4 `quality-guidelines.md` 的「Java 后端 Javadoc 规范」整节（约 190 行）删除；`backend/index.md`、`guides/cross-layer-thinking-guide.md`、`backend/business/README.md` 中的 Javadoc 引用同步清理。
- R5 两处 spec 里的「代码注释明确…」引用必须改写，否则变成悬空引用：
  - `adr/0011-evidence-fail-closed-authority-boundary.md` → `app/rag/retrieval.py:300`
  - `backend/agent-ui-actions.md` → `client/src/pages/AnimeIndex.tsx:37,42`
- R6 pre-commit 增加守卫：暂存的 `.java` 文件不得含 `/**`。
- R7 删除必须用**字符串感知的状态机**，不得用跨行正则。

## Constraints

- 不得修改任何程序行为。删完必须 `mvn test`、`pytest`、`npm test`、`typecheck`、`lint` 全绿。
- 不得用 `--no-verify` 绕过 pre-commit。
- 不建 AST 删除器（用户选择「直接删」，状态机已实测足够）。
- 不重写 `@tool` 为显式 `description=` 参数（无测试覆盖，风险与收益不成比例）。

## 实测证据（用于验收复现）

**正则不可用**：朴素 `/\*.*?\*/` 在 `SecurityConfig.java` 上误吞 45 行真代码 —— 因为 `"/api/client/auth/**"` 这个字符串含 `/**`，正则从字符串内部起吃，把 `.requestMatchers(...)` 整块删除。

**状态机可用**：字符串感知扫描全仓 256 个 Java 文件，结果——括号失衡 0 个文件；删除非空行 12,142（与注释统计完全吻合）；合成用例（字符串含 `/**`、`*/`、`//`）3/3 保留。

**`@tool` 硬阻断**：`uv run python -c "..."` 实证，无 docstring 的 `@tool` 抛 `ValueError`。

## Acceptance Criteria

- [x] AC1 `grep -rn '/\*\*' backend/business --include='*.java'` 返回空。
- [x] AC2 `@tool` 的 18 个 docstring 全部保留；`uv run python -m pytest tests/agent` 通过。
- [x] AC3 59 处 `# noqa` 与前 3 处 eslint 指令全部保留；`ruff check` 与 `eslint` 全绿。
- [x] AC4 `argparse --help` 对两个 CLI 仍输出非空 description。
- [x] AC5 `mvn -B test -f backend/business/pom.xml` BUILD SUCCESS。
- [x] AC6 `uv run python -m pytest` 1187 passed；`npm test` 281 passed；`typecheck`、`lint` 干净。
- [x] AC7 `quality-guidelines.md` 无 `Javadoc` 字样；`check-doc-facts.mjs` exit 0。
- [x] AC8 R5 的两处 spec 引用已改写，不再指向已删除的注释。
- [x] AC9 pre-commit 守卫实测：暂存一个含 `/** */` 的 `.java` 文件，钩子 exit 1。

## Notes

- 分 3 次提交：`pojo/entity`（5,532 行，最大风险点）、`pojo/其余`（2,272 行）、其余 8 模块 + Python + TS + 规范（合计 < 5000）。
- 仓库已有先例 `09-28-backend-lombok-removal`：当时留了完整 PRD 才能追溯「为什么移除」。本任务的 PRD 起同样作用 —— 一年后没人知道注释是决策删的还是疏忽丢的。

## 完成记录（2026-12-07）

11 个提交，净删 15,788 行（Java 33,025→21,842 / Python 34,074→29,680 / TS 15,642→15,431）。

九个 AC 全部实测。三处实施时才发现的问题：

1. **Java 文本块判定顺序写反** —— `"""` 分支写在 `c == '"'` 之后，永不触发。仓库里 `MinioConfig.java` 有 1 处文本块，靠合成用例才发现。
2. **`@tool` 判据失效** —— `ast.unparse` 对裸装饰器返回 `'tool'`（无 `@`），我按 `@tool` 写正则，导致 18 个工具的 docstring 全被删。dry-run 后验证 `build_subject_detail_tool(...).description` 才发现。
3. **pre-commit 守卫误拦 URL** —— 初版 `grep -l '/\*\*'` 把 `requestMatchers("/api/client/**")` 当 Javadoc。收紧为 `^[[:space:]]*/\*\*`。

后续补的 34 条回归测试（`scripts/dev/test_strip_comments.py`）覆盖上述全部，三个变异均 KILLED。

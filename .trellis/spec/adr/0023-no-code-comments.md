# 0023 — 不写代码注释：注释归 spec 与 git log

- **状态**：accepted
- **记录日期**：2026-12-07
- **取代**：`backend/quality-guidelines.md` 原「Java 后端 Javadoc 规范」整节（2026-09-16 实施，2026-12-07 撤销）
- **相关**：[backend/quality-guidelines.md](../backend/quality-guidelines.md#代码注释)、[0022](./0022-ui-primitives-hoisted-to-shared.md)

## 背景

2026-09-16 起，本仓库要求 Java 全部声明（类型、手写方法、pojo 全部字段）覆盖 Javadoc，并对内容密度、标签、接口继承给出细则。规范落地后注释量增长到 12,564 行，占 Java 手写代码的 36%。

同期出现三个信号：

1. **注释与实现漂移，且没人发现。** `label.tsx` 两端行为不同（一端 radix `LabelPrimitive.Root`、一端原生 `<label>`），`htmlFor` 关联与 disabled 传播因此不一致 —— 而两端都在注释里宣称自己是"标签组件"。这个漂移存在了数周，靠 ADR 0022 合并组件时才暴露。
2. **注释复述签名。** 实测 4,669 行是访问器头顶的机械 Javadoc，如 `@return 日文/英文名` 配 `public String getNameCn()`。签名已经说完的话，注释再说一遍。
3. **检查器退役但规范仍写"有效"。** `check_javadoc.py` 于 2026-10-04 删除（提交 `721d5c71`），但规范里留了一段 Warning 说"上述规范仍然有效"。规范失去了机械执行，只能靠人工审查 —— 而人工审查无法穷举无意义表述。

## 决策

**代码里不写解释性注释，不写声明级 Javadoc。** 需要记录"为什么"时写进 `.trellis/spec/` 或 ADR；需要追溯"哪次改动"时用 `git log` 与提交信息正文。

保留的唯一例外是**运行时必需的**四类（删了会改变行为或让工具报错）：

| 类别 | 为什么不能删 | 判据（可机械判定） |
|---|---|---|
| `@tool` 装饰函数的 docstring | LangChain 把它当工具描述发模型；缺失时 `from_function` 抛 `ValueError` | 函数有 `@tool` 或 `@tool_call_status` 装饰器 |
| `argparse(description=__doc__)` 引用的模块 docstring | 删了 `--help` 变空 | 模块内含 `description=__doc__` |
| `# noqa` / `# type: ignore` / `# pragma:` / `# fmt:` | 是 ruff/mypy 的输入 | 注释文本匹配指令前缀 |
| `eslint-disable-*` / `@ts-expect-error` / `@ts-ignore` / `/// <reference` | 是 eslint/tsc 的输入 | 注释文本匹配指令前缀 |

判据全部是**语法层面可判定的**，不依赖"这条注释有没有价值"的主观判断 —— 这正是它与"按质量删"的区别。

## 备选方案

1. **保留 Javadoc 规范。** 未采纳 —— 规则有三个漏洞：无自动检查（检查器已退役）、数量指标缺失（"1 句"无法验收）、与实现漂移的风险在长周期上高于收益。12,564 行注释没有一行阻止过 bug，而漂移本身制造过一次。
2. **按质量删（保留"为什么"、删掉复述签名的）。** 未采纳 —— "为什么"的判断不可机械化，代码审查时必然产生分歧；且实施成本高于全删（每个文件都要读一遍再判断）。
3. **全删 + 保留运行时必需的。** 采纳。

## 后果

**正面**

- 删 15,000 行以上（Java 12,564 + Python 2,786 + TS 603）。
- 消除"注释与实现漂移"这一类失效 —— 没有注释就没有可漂移的东西。
- 审查时只看代码，不必核对"注释说的和代码做的是否一致"。

**代价与陷阱**

- **丢掉了 4 处真实知识。** 删前逐条核对过，这些内容已迁移到 spec：
  - `retrieval.py` 的「部分失败或整体失败的响应绝不能静默回退」→ `adr/0011`
  - `AnimeIndex.tsx` 的「以 URL 为唯一来源」→ `backend/agent-ui-actions.md`
  - 其余关键约束原本就在 spec 里，注释只是复述。
- **新人读代码时少了一个上手入口。** 缓解方式是 `spec/backend/index.md` 的 Pre-Development Checklist。
- **注释已删除，无法从 git 历史之外找回"当时怎么想"。** 这是有意的取舍：`git log` 与 Trellis 任务的 PRD 承担这个职责，而它们的存活率高于注释（注释会被重构冲掉，还会随代码一起被误改）。
- **守卫只拦 Java 的 `/**`。** Python/TS 的解释性注释没有机械守卫，靠 review 与本节规范。若要补齐，需要再写两个检测器，收益低于成本。

## 验证记录（2026-12-07）

- `mvn -B test`：BUILD SUCCESS，16 测试全绿；`backend/business` 0 行 Javadoc。
- `pytest`：1187 passed；`ruff check` 干净。
- 18 个 `@tool` 的 `description` 与删前逐字相同（`build_subject_detail_tool(Fake()).description == '获取番剧详细信息。subject_id: 番剧 ID'`）。
- `jobs/indexer/shadow_eval.py --help` 正常输出 usage，模块 docstring 保留。
- `npm test`：281 passed；`typecheck` 0 错误；`eslint` 干净；3 处 `eslint-disable` 保留。
- 删除工具是字符串/模板字符串感知的状态机，不是正则：实测朴素 `/\*.*?\*/` 会在 `SecurityConfig.java` 上误吞 45 行真代码（字符串 `"/api/client/auth/**"` 含 `/**`）。

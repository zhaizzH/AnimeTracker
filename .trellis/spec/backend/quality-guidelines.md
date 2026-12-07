# 后端质量与代码注释规范

同层相关规范按主题合并；目标设计与当前实现的状态标记保留，各章节约束继续有效。

- [后端质量门禁](#后端质量门禁)
- [代码注释](#代码注释)

## 后端质量门禁

### 质量门禁分层

```bash
cd backend/business
mvn -B clean test

cd ../agent
uv run pytest
```

命令按变更范围分层；**CI 究竟跑哪几步不在本表内**，以 `.github/workflows/ci.yml` 为唯一来源。

| 层级 | 当前命令/要求 | 适用范围 |
|---|---|---|
| CI 强制 | **以 [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) 为准**，本表不复述 CI 现状 | 每次 push/PR 的现行工作流 |
| 提交前 | 运行受影响模块的测试；跨层改动至少补一条成功和一条权限/失败路径 | 普通代码改动 |
| 交付前 | Java 配置迁移/模块边界运行 `mvn -B clean test`；前端可交付变更运行 `npm run build` | 配置、边界、构建产物或跨层契约变更 |

（CI 的 JDK/Node/Python 版本与全部执行步骤见 `.github/workflows/ci.yml`，本文不复述。）

### 当前测试基线

> 测试通过**数字不在此记录**：这是硬约束，不是建议。`scripts/dev/check-doc-facts.mjs` 会扫描全仓 Markdown，
> 出现「N 个测试文件」「N 个用例」即报错——手抄基线已两次与实际不一致（152→125 笔误、814 与 862 两段并存）。
> 要报数字时现场跑下面的命令，不要把历史通过数写进规范。
>
> ```bash
> cd backend/agent && uv run pytest -q      # Python
> cd backend/business && mvn -B clean test  # Java（必须 clean）
> cd frontend && npm test && npm run typecheck
> ```

- **契约测试套件**（`tests/contracts/`，2026-10-22 新增）：CI 在 `uv run pytest` 之前单独跑 `contract drift (agent <-> openapi)` 一步。范围与盲区见 [Agent↔Business 契约测试](./contract-tests.md)；**它只证明 agent 与 `docs/spec/openapi.yaml` 一致，不证明契约与 Java 源码一致**。

- Java `app` 模块包含配置迁移回归测试：`AppConfigurationBindingTest`、`SecurityConfigAuthorizationTest`、`CookieOriginFilterTest`、`AgentConfigTest` 与 `ArchitectureBoundaryTest`。
- Python 已有 importer、indexer gate、shadow eval、release store、容量报告和 RAG 故障矩阵回归用例。
- Python 还有 `tests/jobs/backfill`、`tests/jobs/scheduler`、`tests/adapters`、`tests/entities`、`tests/evals`、`tests/agent` 与 `tests/contracts`。Prompt 字符串断言只证明文件内容，不能证明模型始终使用中文，也不能证明进程已经刷新 Prompt。
- `tests/adapters/test_llm_factory.py` 是 LLM 工厂的**构造契约**测试（不触网）：钉住 DeepSeek 的 `max_tokens` 旧字段名、`extra_body.thinking` 思考透传、`reasoning_content` 由 `ChatDeepSeek` 自行捕获（项目侧补丁已删），以及「`provider=dashscope` 必须报错」。
- 该文件还钉住一条**测试隔离隐患**：某些用例会 import `main.py`，它调用 `load_dotenv()` 把真实 `.env` 灌进 `os.environ`，此时 `Settings(_env_file=None)` 仍能读到真实 Key。断言「无 Key 应报错」时必须显式传 `deepseek_api_key=""`，否则用例会随本地 `.env` 的存在与否而红绿不定。
- Java 配置迁移必须使用 `clean`，避免旧 `target/classes` 中的配置类造成重复 Bean 或假成功。
- MyBatis `type-aliases-package` 会把实体简单类名注册为不区分大小写的别名；实体类名若与 MyBatis/JDK 内置类型冲突，必须显式使用 `@Alias` 绑定业务别名（回归见下文「验证粒度」）。
- 这些用例覆盖配置绑定、授权矩阵、Cookie Origin、Agent 超时/Trace/SSE 和模块边界；不启动完整 `AppApplication`，不连接真实 MySQL、Redis、MinIO 或 Python Agent。
- 新增业务分支应补最小回归测试；修复契约漂移时优先增加跨层或适配器测试。
- **写 SQL 测试用 `tests/jobs/_sql_stub.py::StubSession`，不要手写 session 桩。**它强制「SQL 里的 `:name` 必须都在 params 里」和「写语句的 rowcount 必须显式」——手写桩这两件都不查，已经导致过「漏传绑定参数仍全绿」和「围栏断言恒绿」。需要新能力就往桩上加，`tests/jobs/test_sql_stub.py` 里有源码守卫禁止第二份。（已知例外：`tests/jobs/indexer/test_shadow_eval.py` 的假件模拟的是 Connection，不是 Session。）
- `ArchitectureBoundaryTest` 必须排除测试类，否则测试夹具中的 `app` 引用会污染下层边界判断。

### 已知 flaky 测试

- **backlog**：`tests/rag/test_air_status.py::test_both_call_sites_use_the_shared_function` 曾于 2026-10-05 在全量 `uv run pytest` 中偶发失败（单独运行该文件通过，现象指向测试隔离/顺序依赖而非源码缺陷），此后全量多次重跑未复现。处置：首次失败先重跑确认；修复隔离另起独立任务。禁止把「重跑即绿」当作常态接受，flaky 会腐蚀门禁信任。

### 已知覆盖债务

- Java 已补充登录、刷新和注销编排单测，以及认证存储/绝对寿命、导入错误分类和 Converter 边界回归；仍缺收藏进度事务、管理写操作和完整 Controller 集成回归。SSE 控制器单测不替代真实代理集成。
- Python 已有 Agent 图路由、SSE 持久化失败单测，但尚无 SSE 断开、真实 Redis/Business/Embedding 集成、灰度告警采集、importer 锁/恢复和 scheduler 重叠场景的完整自动化覆盖。
- 当前测试基线只能证明列出的配置与指标用例通过，不能替代上述高风险路径；新改动必须按风险补测试。

> `xfail(strict=True)` 仍是本项目的缺陷登记方式（严格模式在缺陷修复后强制清理标记），但 2026-10-15 实测已 **无任何 xfail 标记**；新增标记时同步更新对应契约章节。

### Scenario: RAG 发布完成与灰度质量证据

> 完整的 Gate 阈值、双 shadow 顺序、灰度观察、回滚与清理契约统一在 [RAG 检索与版本发布契约](./rag-retrieval-contract.md#3-contracts)，本节不重复。

本文件只加一条质量证据要求：任务归档前必须有可复核的灰度记录（观察起止时间、release、功能开关状态、成功/错误率、P95、Evidence completeness、告警和回滚结果），且 gate 单测覆盖版本/阈值/报告缺失/`RELEASE_CANDIDATE`、release store 单测覆盖 ACTIVE 唯一性与事务切换。缺少灰度起止或回滚记录时任务保持未完成，不得归档；不得用 gate PASS 代替灰度确认，也不得用人工口头结论补写不存在的指标数值。

### Scenario: 可追溯 Golden Case 评测数据集

#### 1. Scope / Trigger

- 触发：新增、重建或审核 RAG golden cases；尤其是将离线定义集提升为真实发布门禁时。
- 目的：防止用脱离真实数据库的占位 Subject ID 或 mock 结果冒充 120-case 线上评测。

#### 2. Signatures

- 生成命令：`python -m tests.evals.generate_golden_cases --output tests/evals/golden_cases.json`。
- `load_golden_dataset(path) -> {metadata, cases}`；旧数组格式只允许兼容读取，生产数据集必须使用 envelope。
- `GoldenTrace` 必须包含 `snapshot_id`、`captured_at`、`evidence_id`、`sql_template`、`parameters`、`source_tables`、`result_count`、`result_ids_hash`、`index_version`、`profile_version`。

#### 3. Contracts

- 生成器只能执行只读 SQL；真实快照不足恰好 120 条时必须失败，不得补写虚构用例。
- 生产数据集必须包含恰好 120 条 case，且每条 evidence ID 唯一；所有 case 绑定同一 snapshot/index/profile 版本。
- `DEFINITION_ONLY` 只表示事实快照定义完成；只有 ACTIVE release、真实服务回放和五份同版本 gate 报告通过后，才可标记评测通过。

#### 4. Validation & Error Matrix

| 条件 | 必须行为 |
|---|---|
| 结果集无法由当前快照查询得到 | 拒绝生成或退出非零，不写入不完整数据集 |
| schema signature 未覆盖 case 使用的实体表 | 拒绝生成，补齐 `subject/episode/person/character` 等来源表 |
| case 数量不是 120 | 拒绝生成；不得用 placeholder ID 填充 |
| 无 ACTIVE release | 保持 `DEFINITION_ONLY`/`BLOCKED_NO_ACTIVE_RELEASE`，不得生成通过型 gate 报告 |

#### 5. Good/Base/Bad Cases

- Good：从真实 Subject、alias、关系和实体表查询结果生成 case，并保存结果 ID hash 与 SQL 模板。
- Base：只有定义集完成、release 尚未激活时，报告明确写出阻断原因。
- Bad：复制旧的经典作品 ID、把离线 mock 指标写成 120/120，或跳过真实 SQL 验证。

#### 6. Tests Required

- 断言生产数据集为 120 条、分类配额正确、evidence ID 唯一、快照和版本一致。
- 断言生成器在不足 120 条或 SQL 结果为空时拒绝写入。
- 真实 release 激活后再运行 Business → Vector Set → Evidence 回放，并断言五份报告版本一致。

#### 7. Wrong vs Correct

##### Wrong

```python
expected_subject_ids = [1, 2, 3]  # 复制旧 mock case，未绑定当前快照
```

##### Correct

```python
result_ids = execute_snapshot_query(connection, params)
if not result_ids:
    raise RuntimeError("真实快照没有可验证结果")
trace = GoldenTrace(
    snapshot_id=snapshot_id,
    evidence_id=f"{snapshot_id}:{case_id}",
    result_ids_hash=sha256_ids(result_ids),
    index_version=index_version,
    profile_version=profile_version,
)
```

### 代码注释

- 本仓库不写行内解释性注释与声明级 Javadoc：删注释后 `git log` 能回答「为什么」，
  注释只会与实现漂移（见 [ADR 0023](../adr/0023-no-code-comments.md)）。
- 唯一例外是运行时必需的四类：`@tool` 的 docstring（LangChain 当工具描述发给模型，
  缺失时 `from_function` 抛 ValueError）、`argparse(description=__doc__)` 引用的模块
  docstring、`# noqa` / `# type: ignore` 等 lint 指令、TS 的 `eslint-disable` 与
  `@ts-expect-error`。
- 需要解释设计意图时写进 `.trellis/spec/` 或 ADR，不写进代码。
- `scripts/hooks/pre-commit` 会拒绝仍含 `/**` 的 Java 暂存文件。

### 代码审查清单

- 依赖方向符合 `directory-structure.md`，外部能力经 Gateway/Protocol 注入。
- API 路径、字段、错误码与 OpenAPI、前端 shared、Java/Python 路由保持一致。
- Agent 写操作仍需预览与确认，执行参数来自系统状态。
- 日志不包含敏感数据，traceId 跨 Spring ↔ Agent ↔ Business 回查可关联。
- Schema、事务、幂等和清理路径具有失败收尾与回滚方式。
- 待确认动作写入失败不得被裸 `except: pass` 隐藏；健康探针必须核对 Security 放行和匿名响应。

### 验证粒度

- Java 接口改动：至少运行 Maven，并手工核对 Controller → Service → Mapper。
- Agent 图/工具改动：运行 pytest，并验证 SSE start/delta/end 与断开路径。
- importer/indexer 改动：测试 dry-run、锁释放、断点续传或 fail-closed gate。
- 跨层改动：从浏览器 API 调用一路核对到存储，再核对返回类型。
- 配置改动：同步示例文件，确认日志不会打印真实密钥；若是 Java 配置迁移，补齐上述五类测试并运行 `mvn -B clean test`。
- MyBatis 类型别名：在 `mybatis-plus.type-aliases-package` 扫描包中新增名为 `Character`、`String` 等与内置别名冲突的实体类时，必须显式指定业务别名（如 `@Alias("BangumiCharacter")`），断言业务别名解析到实体类、内置别名仍解析到 JDK 类型，再运行 `mvn -B clean test`。

### Git 提交信息

- 首行使用 `.gitmessage` 约定：`<type>(<scope>): <中文描述>`，描述不超过 50 个字符；`type` 使用 `feat`、`fix`、`docs`、`style`、`refactor`、`perf`、`test`、`chore` 或 `ci`。
- 项目内 Trellis 自动提交也必须使用中文描述，例如 `chore(任务): 归档 xxx`、`chore: 记录开发日志`，不能保留英文 `archive` 或 `record journal`。
- **已下沉为 `scripts/hooks/commit-msg`**（2026-11-23）：type 白名单、描述必含中文、50 字上限三条全自动拦。
  钩子通过 `git config core.hooksPath scripts/hooks` 生效（clone 后执行一次；钩子文件随仓库走，
  不复制到 `.git/hooks`）。详细排障笔记在本机文件 `docs/agents/local-env.md`（被 `.gitignore` 忽略，
  换机不存在），跨机器的依据就是这行命令与 `scripts/hooks/commit-msg` 本身。
  `Merge` / `Revert` / `fixup!` / `squash!` / `amend!` 开头的信息放行。
- 首次 clone 后不用 `git config --local commit.template`：`commit-msg` 已按模板同一套规则校验。

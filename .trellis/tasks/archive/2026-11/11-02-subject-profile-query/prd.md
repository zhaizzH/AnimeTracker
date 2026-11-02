# subject→profile 读模型收成一个查询

父级来源：架构评审候选 #4（[archive/2026-11/11-02-architecture-review](../../archive/2026-11/11-02-architecture-review/prd.md)）

## Problem Statement

同一条 `Subject` 的 profile 读投影写了两份：

- `jobs/importer/repository.py:666-693`（`_profile_source`）
- `jobs/indexer/repository.py:121-169`（`load_subject`）

四个 `GROUP_CONCAT` 子查询与「可信标签」查询逐字相同，只有 indexer 多选了 8 个列并带 `s.type=2 AND s.nsfw=0` 过滤。

两边都经 `app/rag/profile.py::build_subject_profile` 算 `content_hash`。indexer 在 `main.py:151` 用它做判据：`profile.content_hash != job.content_hash` 时**把当前 job 原子重置成新 hash 的 pending**，下一轮重新生成 embedding。也就是说两份投影一旦漂移（新增一个别名来源、改分隔符、加一个 credit join），表现是**无限重入队**，没有报错面、没有告警，只有 embedding 费用在涨。

今天两份逐字相同，所以没坏。约束没有 owner，这才是要修的。

## Solution

一个 `SubjectProfileQuery`：一条 SQL 选全部列，返回冻结的 `SubjectProfileRow`（含 `SubjectProfileSource` 与可选索引元数据）。两侧变成薄适配：

- importer：`row.source` → `build_subject_profile`
- indexer：`row.source` + `row.meta` → `IndexSubject`

`type=2 AND nsfw=0` 从隐形分歧变成显式参数 `indexable_only`。

## User Stories

1. 作为维护者，我希望 profile 读投影只有一份 SQL，这样改别名/标签/主创来源时不会只改一边。
2. 作为维护者，我希望「两侧产出的 `content_hash` 必须相同」由测试钉住，这样漂移会在 CI 红，而不是在生产的 embedding 账单上显形。
3. 作为维护者，我希望 `type/nsfw` 过滤是显式参数而不是藏在某份 SQL 的 `WHERE` 尾巴里，这样接入第三个消费方时不用猜。
4. 作为运维，我希望索引任务不会因为读模型漂移而无休止重入队。
5. 作为用户，我希望 profile 文本稳定，这样同一部番不会反复被重新 embedding 导致检索结果抖动。

## Implementation Decisions

- 新增 `backend/agent/app/rag/profile_source.py`：
  - `SubjectProfileRow`（frozen dataclass）：`subject_id`、`source: SubjectProfileSource`、`meta: SubjectIndexMeta | None`
  - `SubjectIndexMeta`（frozen）：`year`、`quarter`、`score`、`rating_total`、`collection_total`、`air_status`、`type`、`nsfw`
  - `SubjectProfileQuery(session, *, trusted_tag_min_count)`
    - `read(subject_id, *, indexable_only: bool = False) -> SubjectProfileRow | None`
- 一条 SQL 选全部列（多选的 8 列成本可忽略），可信标签查询同文件内私有方法。
- `indexable_only=True` 时追加 `s.type=2 AND s.nsfw=0`，读不到返回 `None`；`False`（importer）不加过滤，读不到仍然 `None`（由调用方决定是 `_MissingEntity` 还是 `NoResultFound`）。
- importer 的 `_profile_source` 删除，改调查询；indexer 的 `load_subject` 保留签名，内部改调查询。
- 两个 `_split` / `_split_values` helper 合一（放查询模块内）。
- `build_subject_profile` 不改。

## Testing Decisions

- 好测试：只断言外部行为。**核心契约用例**：同一 subject 经 importer 路径与 indexer 路径各算一次 `content_hash`，必须相等——它不关心 SQL 怎么写，只关心两侧一致。
- 第二类：`indexable_only` 的语义——`type!=2` 或 `nsfw=1` 时 indexer 路径拿到 `None`、importer 路径拿到完整 row。
- 第三类：漂移可被杀——在查询里临时多加一个别名来源，契约用例必须转红（变异验证，跑完还原）。
- 现状测试先例：`backend/agent/tests/jobs/importer/test_contract_drift.py`、`tests/jobs/indexer/test_main_multi_entity.py`。生产库在测试里怎么造数据，沿用这两个文件的做法。

## Out of Scope

- 不改 `build_subject_profile` 的文本格式（改了就等于全量 re-embed）
- 不动 job 队列与 lease（评审候选 #1，受 ADR 0009 约束）
- 不改 importer 是否给非索引条目入队的行为
- 不碰 DDL

## Further Notes

这条是四条候选里唯一贴着 DDL 的，但**不改 schema**：只把两条读路径收成一条。

## 实施记录

- 新增 `app/rag/profile_source.py`：`SubjectProfileQuery.read(subject_id, *, indexable_only)` 返回 `SubjectProfileRow(source, meta)`；SQL 一条，门控只在末尾追加 ` AND s.type=2 AND s.nsfw=0`。
- importer 删掉 `_profile_source` 与 `_split_values`，indexer 删掉 `load_subject` 里的 48 行 SQL 与 `_split`/`_optional_*`。
- indexer 读不到时抛 `NoResultFound`，与改造前 `.one()` 的失败语义一致（`_is_missing_entity` 依赖它，错误码不变）。
- 契约测试 `tests/rag/test_profile_source.py`（7 条）：门控不改变 content_hash、门控只追加谓词、投影字段映射、缺失返回 None、`split_values` 语义。
- 原有 `test_profile_source_must_match_indexer_load` 断言的是「两个内部方法各自 SQL 有 GROUP_CONCAT」，接缝已不存在；换成 `test_profile_projection_lives_in_one_module`：两个 repository 源码里不得出现 `GROUP_CONCAT`，必须引用 `SubjectProfileQuery`。
- 变异验证两条：门控版另写一份投影 → `test_gate_only_appends_predicate` 红；往 indexer 里再塞一条 `GROUP_CONCAT` → 新守卫红。均已还原。
- 门禁：`uv run pytest tests/` 940 passed，`uv run ruff check .` 通过。

### 已知局限

契约测试用桩 session，不经真实 MySQL，所以它证明的是「门控不改变投影」「投影只有一份」，不是「SQL 在真实库上等价」。防止漂移靠的是结构（只有一份 SQL），不是数据库往返。

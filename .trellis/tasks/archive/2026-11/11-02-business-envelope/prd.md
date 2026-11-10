# BusinessGateway 接口收窄

来源：架构评审候选 #7（[archive/2026-11/11-02-architecture-review](../../archive/2026-11/11-02-architecture-review/prd.md)）。

## Problem Statement

`app/agent/ports.py` 的 `BusinessGateway` 有 7 个方法，**全部**返回 `dict | list | None` —— 接口对载荷什么都没声明，于是信封知识泄漏到三个消费方，各自猜键名优先级：

| 位置 | 猜法 |
| --- | --- |
| `app/rag/authority.py:14 items_of` | `items` → `candidates` → `content` |
| `app/rag/entity_resolution.py:58 safe_resolved_subject_ids` | `items` → `content` → `data` |
| `app/agent/client/actions/subject_resolution.py:295 _search_rows` | `content` → 裸 list |

再加两处：

- `token` 作为**每次调用**的实参重复 7 次，而同一次 run 里它是常量。
- `indexVersion` 是上游索引发布指针（`authority.py:35` 校验它不含 `:` 和空白），由 Business 产出、由 agent 校验，但没有任何模块同时拥有这两件事。

## Solution

1. `BusinessEnvelope`（`app/adapters/business_http.py` 内或同目录）拥有解包：`items(response)`、`error(response)`、`index_version(response)`。三个消费方改调它，不再各自猜键名。
2. `BusinessGateway.for_user(token)` 返回一个绑定了凭据的适配器，方法签名去掉 `token` 参数。认证从「每次调用必传」变成「构造时绑定」。

## 验收

- [x] 三处信封解析（`items_of` / `safe_resolved_subject_ids` / `_search_rows`）至少两处改为调用 `BusinessEnvelope`
- [x] `ports.py` 里 `token: str | None` 的出场次数从 7 降到 0（网关方法签名内；唯一保留的是绑定点 `for_user(token)`）
- [x] `token` 泄漏到调用方的地方由各自的构造函数承担；行为（401 透传、错误体形状）不变
- [x] `tests/contracts/test_http_contract.py` 全绿（749 行，断言的是形状，不是键名优先级）
- [x] 新增用例：三条不同的信封形状（`items` / `content` / 裸 list）走同一个解析器得到同一结果

## 测什么（接缝）

| 接缝 | 抓什么 | 漏什么 |
| --- | --- | --- |
| `BusinessEnvelope`（新增，纯函数） | 三种信封形状、错误体、`indexVersion` 校验 | 真实 HTTP 行为 |
| `BusinessGateway.for_user(...)`（改动） | 凭据绑定、未认证路径 | 各 endpoint 的业务语义 |

## 非目标

- 不改 Java 侧（`ClientSubjectServiceImpl` 的 8 条读路径不动）
- 不改 HTTP 超时、重试、错误码映射
- 不合并 `BusinessGateway` 与 `BusinessEnvelope`

## 风险

`for_user` 会改动 23 个调用点的签名。建议分两步：先加 `for_user` 并保留旧方法（expand），再逐目录迁移，最后删旧签名（contract）。这与 `job-queue` 的推进方式一致。

## 实施记录 · 第 1 片（信封解析）

- 新增 `app/adapters/business_envelope.py`：`items` / `is_error` / `error_message` / `index_version`，29 条用例。
- 三处消费方改为委托（保留原函数名，行为契约不变）：`rag/authority.py` 的 `items_of` 与 `index_version`、`rag/entity_resolution.py` 的 `is_error`、`agent/client/actions/subject_resolution.py` 的 `_search_rows`，以及 `safe_resolved_subject_ids` 的行提取。
- 键名优先级固定为 `items → candidates → content → data`（此前三处各不相同）。

### 抓到的回归（测试拦下，未进主干）

第一版 `items()` 统一返回 `[]`，于是 `safe_resolved_subject_ids` 分不清「形状畸形」与「空结果」：
`{"message": "ok"}` 这类畸形响应被当成「没有结果」放行，**fail-closed 变成 fail-open**。
`tests/rag/test_entity_filters.py::test_malformed_resolver_root_is_fail_closed` 当场转红。

修正：`items()` 返回 `list | None`，`None` 表示**形状无法识别**，与「识别到但为空」的 `[]` 区分开。
需要 fail-closed 的调用方判 `None`；只需要「有没有行」的调用方折成 `[]`。

### 变异验证

- `items()` 的 `return None` 改回 `return []` → 5 条用例转红（含 2 条 fail-closed）
- 删掉 `entity_resolution` 里的 `if rows is None: return [], False` → 2 条转红

### 剩下的片

- `BusinessGateway.for_user(token)` 的 expand（加方法、保留旧签名）
- 逐目录迁移 23 个调用点
- contract：删掉每调用必传的 `token` 参数

## 实施记录 · 第 2 片（for_user 的 expand）

- `app/agent/ports.py` 新增 `BusinessApi`：七个方法与 `BusinessGateway` 同形，**没有 `token` 参数**。
- `BusinessGateway` 增加 `for_user(token) -> BusinessApi`；`HttpBusinessGateway` 返回 `BoundBusinessGateway(self, token)`。
- `BoundBusinessGateway` 把 token 注入每一次内层调用；6 条用例钉住「每个方法都用同一个 token」与「None 保持 None」。
- 旧方法一个没删——调用点可以按目录分批迁移，中途始终可运行。

### 契约测试的连带影响

`tests/contracts/test_http_contract.py` 的白名单按 `file:line` 定位调用点。新增 `for_user` 让
`business_http.py` 的 6 个 `self.request(...)` 整体下移 4 行，于是：
- `_WILDCARD_ALLOWED` 的 `92` → `96`
- `_EXEMPTIONS` 的 `121` → `125`

这类「按行号定位」的断言每次改动适配器都会红一次，属于已知成本；本次没有改造它（超出本任务范围），
但记录在此，供后续决定是否改为按「函数名 + 方法 + 路径」定位。

### 变异验证

`BoundBusinessGateway.request` 不注入 token → `test_request_binds_token` 转红；已还原（`git diff --stat` 只有预期三文件）。

### 剩下的片

- 逐目录迁移 23 个调用点（`app/agent/client/*`、`app/rag/*`）
- contract：从 `BusinessGateway` 的方法签名删掉 `token`

## 实施记录 · 第 3 片之一（collections 读取工具迁移）

- `app/agent/client/collections.py` 的 4 个工具从 `business.request(..., token=user.token)` 改为
  边界处 `business.for_user(user.token)` 绑定一次。
- 契约测试白名单同步：`collections.py` 的 `51` → `53`（插入注释行导致下移）。这是本任务第二次因行号定位而红。

### 迁移暴露的覆盖洞

这 4 个工具**此前没有任何直接用例**。改完之后即使 token 绑错也不会红——所以本片先补
`tests/agent/test_collection_read_tools.py`（7 条），再谈继续迁移。

### 第一版测试是假绿

第一版替身自己实现了 `for_user`，等于把被测的绑定逻辑替身掉：
把 `HttpBusinessGateway.for_user` 改成 `BoundBusinessGateway(self, None)`，7 条用例仍然全绿。

修正：替身继承真实 `HttpBusinessGateway`，只替换 `request`。改完后：
- `for_user` 丢掉 token → 4 条转红
- 某个调用点传错 token → 1 条转红

> 一条行为等价、注定杀不掉的变异：「退回 `business.request(..., token=...)`」仍然绿——两条路径发出的
> token 相同。本测试守的是「token 绑没绑上」，不是「有没有走 for_user」。这正是它该守的层级。

### 剩余

`app/agent/client/actions/*` 与 `app/agent/client/collections.py` 以外的 15 个调用点；每处迁移前先确认
该工具有直接用例，没有就先补——否则与这次一样，改错也不会红。

## 实施记录 · 第 4 片（client 与 RAG 迁移 / contract）

第 3 片之后剩 8 处调用点仍传 `token`。本片一次收完，并删掉网关方法上的 7 个 `token` 参数。

### 先撞到的约束：RAG 是单例

`main.py:144` 构造一次 `RagRetrievalService`，全进程共用；token 按请求从 `user.token` 进入。
所以 `for_user` **不能**放在构造期（会把一个用户的凭据绑进单例）。
绑定点落在 `RetrieveSubjectsUseCase._lookups(mode, token)`，检索层由此不再接触 token。

- 新增 `RagLookups`（frozen dataclass）：`authority` / `business_search` / `evidence` / `resolve` / `lexical`。
- `RagRetrievalService.retrieve(query, *, lookups, ...)` 取代原来的 5 个 per-call 覆盖参数 + `token`。
- `authority.enrich_evidence(candidates, evidence_lookup)`、`entity_resolution.resolve_entity_subject_ids(query, resolve_lookup=)` 去掉 `token`。
- `main.py._business_fallbacks(business)` 改为 `_business_search_builders()`：每个 mode 返回「api → 检索函数」的构造器。
- `shadow_eval.py` 用 `gateway.for_user(token)` 建同样的 lookups。

### client 侧

5 处（collection_progress ×2、collection_state、collection_type、wishlist）+ `subject_resolution` 两处 + `subject_authority.filter_authoritative`：
函数签名从 `(ids, business, token)` 改成 `(ids, api)`，调用点绑定一次。另有 `redis/user_preference.load` 改 `for_user`。

### ports.py 的终点形态

`BusinessGateway` 只剩 `for_user(token) -> BusinessApi`；七个带 token 的方法是
`HttpBusinessGateway` 的实现细节，只由 `BoundBusinessGateway` 调用。

### 测试替身：继承真实网关

第 3 片的教训（替身自己实现 `for_user` = 假绿）推广到全部替身：
`test_collection_progress` / `test_collection_type` / `test_wishlist` / `test_subject_resolution` /
`test_graph_post_routing` / `test_preview_contract` 的替身改为继承 `HttpBusinessGateway`，只覆盖 `request` 或领域方法。

RAG 侧新增 `tests/rag/_harness.py`：`build_retrieval(...)` / `build_use_case(...)` 把「服务 + 已绑定 lookups」绑成对象，
`retrieve(token=...)` 仍被接受并忽略，因此既有断言无需改写。

### 一条死路径测试被改写

`test_fault_matrix.py::test_no_evidence_still_works` 断言「不提供 evidence_lookup 时照常返回」。
生产侧始终传 `api.batch_evidence`，该分支不可达。改为
`test_missing_evidence_response_fails_closed`：无 Evidence 响应即 fail-closed（`evidence_unavailable`）。

### 变异验证

- `use_case._lookups` 里 `for_user(token)` → `for_user(None)`：`test_use_case_binds_request_token` 转红（本片新增该用例才拦得住）。
- `BoundBusinessGateway.request` 不注入 token：`test_collection_read_tools` 4 条转红。
- 两处均已还原（`cp` 备份 + 覆盖，未用 `git checkout HEAD --`）。

### 结果

`pytest` 1026 passed；`ruff check .` 全绿。契约测试未因行号漂移转红（`business_http.py` 行数未变）。

## 实施记录 · 第 4 片之一（outcome 字段）

接口签名收窄的前半步：先把「这次调用发生了什么」定成类型，再改适配器。

### 加了什么

`app/agent/ports.py`：

- `BusinessOutcome(str, Enum)`：`ok` / `rejected` / `unavailable` / `unknown`。`str` 子类，
  写进 jsonl 事件与日志时不需要转换。
- `BusinessEnvelope`（`@dataclass(frozen=True)`）：`outcome` / `data` / `code` / `message`，
  三个派生属性 `ok` / `retryable` / `indeterminate`。
- `BusinessApi` 的 7 个方法返回 `dict | list | None` → `BusinessEnvelope`。

### 为什么是四个值

- `429` 归 `unavailable` 不归 `rejected`：它虽是 4xx，但用户要做的是「等一会儿」，
  不是「改请求」。
- `indeterminate`（超时）与 `retryable`（连接失败/5xx）必须分开。超时的写操作
  Business 可能已经收到，重试会重复写。Business 侧虽然全是绝对值覆盖或 CAS
  （`CollectionProgressItemExecutor` 用原值做 CAS），但那是对账的**安全前提**，
  不是让消费方可以重试的理由——判据留在信封里。

### 当前不一致（下一步必须接上）

`ports.py` 已声明 `BusinessEnvelope`，但 `HttpBusinessGateway.request` 仍返回
`{"error": True, ...}`。`BusinessApi` 是 `@runtime_checkable` Protocol，只校验方法名，
所以这个不一致**不会让任何测试转红**，只会在评审时暴露。

下一片：`business_http.py` 的三个 `except` 各造一个 outcome，`business_envelope.py`
新增 `classify(response)`，30 个调用点从 `is_error(...)` 改为 `envelope.ok`。

### 变异验证

- `retryable` 改成 `outcome is not REJECTED`（把 `UNKNOWN` 放进来）→ 3 条转红。
- `ok` 改成 `outcome is not REJECTED`（把 `UNAVAILABLE`/`UNKNOWN` 放进来）→ 2 条转红。
- 两处均已还原（`cp` 备份 + 覆盖）。

### 结果

`pytest` 1035 passed（新增 9 条 outcome 用例）；`ruff check app tests` 全绿。

## 审查修订（两轴评审后）

- **P1（已修）**：`BusinessGateway` 收成只剩 `for_user` 后，`agent/tools/subject_catalog.py`（9 处）与
  `navigation_emitter.py:93` 仍在 `BusinessGateway` 类型上调 `.request(...)`，契约漂移且无类型检查拦得住。
  修法不是给它们绑 token：`SecurityConfig.java:80-85` 里 `GET /api/client/subjects/**`、`GET /api/client/tags/**`、
  `POST /subjects/batch`、`POST /subjects/lexical-search`、`POST /evidence/*` 都是 `permitAll`。
  于是新增窄端口 `PublicCatalogPort`（无凭据的公开目录读），`BusinessGateway` 继承它；
  需要身份的调用仍然只能走 `for_user(token)`。运行时零变化。
- **P2（已修）**：`RetrieveSubjectsUseCase.search_builders` 把三个 mode 与 `"lexical"` 混在一个 `Mapping[str, ...]` 里。
  拆成 `business_search_builders`（键 = `RetrievalMode`）与 `lexical_builder`。
- **P2（已修）**：`tests/contracts/test_http_contract.py` 文档串仍指 `main.py::_business_fallbacks`（已改名）。
- **P2（已修）**：`agent-guidelines.md:291` 的守卫行号在本次改动后全部漂移，按实际行号重写。
- **P2（未修，记为后续）**：`RagLookups.evidence` 仍可缺省，`retrieval.py` 保留「未配置 Evidence 时用 authority details」的
  `elif safe:` 分支。生产两侧都必然传 `batch_evidence`（`use_case.py`、`shadow_eval.py`），该分支不可达；
  ADR 0011 也没被违反（它约束的是「enrich 之后不得返回部分结果」）。把字段改成必填要让 20 多处实体过滤用例
  补 Evidence 桩，属于另一个改动。
- **记录项**：`tests/rag/_harness.py` 的 `retrieve(..., token=...)` 兼容参数是有意保留的（既有断言不改写）。

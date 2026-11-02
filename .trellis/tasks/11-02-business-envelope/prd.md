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

- [ ] 三处信封解析（`items_of` / `safe_resolved_subject_ids` / `_search_rows`）至少两处改为调用 `BusinessEnvelope`
- [ ] `ports.py` 里 `token: str | None` 的出场次数从 7 降到 0（网关方法签名内）
- [ ] `token` 泄漏到调用方的地方由各自的构造函数承担；行为（401 透传、错误体形状）不变
- [ ] `tests/contracts/test_http_contract.py` 全绿（749 行，断言的是形状，不是键名优先级）
- [ ] 新增用例：三条不同的信封形状（`items` / `content` / 裸 list）走同一个解析器得到同一结果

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

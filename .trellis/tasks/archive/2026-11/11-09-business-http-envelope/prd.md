# business_http 产出 BusinessEnvelope

> 父任务：`11-02-business-envelope`（in_progress）。本子任务覆盖父任务「第 4 片之二」：
> 第 4 片之一已把 `ports.py` 的 7 个方法收窄到 `BusinessEnvelope`，适配器还没跟上。

## Problem Statement

`app/agent/ports.py` 现在声明：

```python
def batch_subjects(self, subject_ids: list[int], *, exclude_collected: bool) -> BusinessEnvelope: ...
```

`app/adapters/business_http.py` 实际返回的仍是：

```python
{"error": True, "message": "后端服务超时"}      # 超时
{"error": True, "code": 409, "message": "..."}  # 4xx
{"error": True, "message": "后端服务不可用: ..."}  # 连接失败
```

三件事因此同时成立：

1. **协议是空话**。`BusinessApi` 是 `@runtime_checkable` Protocol，只校验方法名，
   所以实现和声明不一致时**没有任何测试会转红**。上一片跑完整套 1035 条用例全绿，
   一行都没发现。
2. **三种失败在类型上无法区分**。超时和连接失败都只留一个 `message` 字符串，
   消费方靠文案里有没有「超时」两个字判断能不能重试。
3. **key 名知识仍靠猜**。`app/adapters/business_envelope.py` 收拢了「成功载荷里有
   `items` 还是 `content`」，但失败形状 `{"error": True}` 仍由 8 处消费方各自判
   （`is_error()` 4 处 + 直接 `get("error")` 4 处）。

## 已定的结论（不要重做这部分分析）

本会话已核对 Java 侧代码，以下结论有 `file:line` 依据，直接沿用：

| 问题 | 结论 | 依据 |
| --- | --- | --- |
| Java 侧要不要改 | **0 行** | `ErrorType` 已含 400/401/403/404/409/429/500/503 |
| 要不要加 `requestId` 幂等 + 对账端点 | **不加** | `CollectionProgressItemExecutor.update` 用原值 CAS；`saveOrUpdate` 对 no-op 判等后返回 409。重试不会重复写 |
| 429 归哪个 outcome | `UNAVAILABLE` | 它是 4xx 但要做的是「等一会儿」，不是「改请求」 |
| 超时后的写能不能重试 | **不能** | `indeterminate` 与 `retryable` 必须是两个属性 |
| 409 会不会被误报成失败 | 已处理 | `collection_type.py:7` 按 NOOP 处理，`:113` 有 `code == 409` 分支 |

`ports.py` 里的 `BusinessOutcome` / `BusinessEnvelope`（含 `ok` / `retryable` /
`indeterminate`）是本任务的既有输入，不重新设计。

## Requirements

- R1：`HttpBusinessGateway.request` 返回 `BusinessEnvelope`，不再返回 dict。
  三个 `except` 各造一个 outcome：

  | 分支 | outcome | code | message |
  | --- | --- | --- | --- |
  | `httpx.TimeoutException` | `UNKNOWN` | `None` | 「后端服务超时」 |
  | `httpx.HTTPStatusError` 4xx（含 401/403/404/409） | `REJECTED` | 响应体 `code` 或 HTTP 状态 | 响应体 `message` |
  | `httpx.HTTPStatusError` 429/5xx | `UNAVAILABLE` | 同上 | 同上 |
  | `httpx.RequestError` | `UNAVAILABLE` | `None` | 「后端服务不可用: …」 |
  | 2xx | `OK` | `None` | `""` |

- R2：`app/adapters/business_envelope.py` 新增 `classify(response)`，是「任意响应 →
  `BusinessEnvelope`」的唯一构造点。`is_error()` / `error_message()` 改为在它之上实现，
  保留函数名与行为（既有 29 条用例不得改动断言）。
- R3：19 个调用点迁移。分布（`grep -rn "\.request(" app/ --include=*.py`，已去掉
  适配器内部 8 处转发）：

  | 文件 | 处数 |
  | --- | --- |
  | `app/agent/tools/subject_catalog.py` | 9 |
  | `app/agent/client/collections.py` | 4 |
  | `app/agent/client/actions/collection_progress.py` | 2 |
  | `app/agent/client/actions/wishlist.py` | 1 |
  | `app/agent/client/actions/collection_state.py` | 1 |
  | `app/adapters/redis/user_preference.py` | 1 |
  | `app/agent/navigation_emitter.py` | 1 |

- R4：4 处直接 `get("error")` 改为 `envelope.ok` / `envelope.code`：
  `user_preference.py:43`、`collection_progress.py:44` 与 `:73`、`collection_state.py:24`。

- R5：401 的用户可见文案不变（「登录已过期，请重新登录」）。它是 `REJECTED` + `code=401`，
  不是独立 outcome——消费方按 `code` 分支。

## 验收

- [x] `pytest` 全绿，且 `tests/adapters/test_business_api.py` 的 15 条不出现断言修改
- [x] 新增用例钉住四件事：超时→`UNKNOWN`、5xx→`UNAVAILABLE`、429→`UNAVAILABLE`、409→`REJECTED`
- [x] 新增用例钉住 `save_collection` 超时的 `envelope.indeterminate is True`
- [x] `grep -rn '{"error": True' app/` 只剩 `collection_state.py` 里与 Business 无关的
      用户上下文缺失（该处不是 Business 响应，允许保留）
- [x] `ruff check app tests` 全绿
- [x] 变异验证：把超时分支的 outcome 换成 `REJECTED` → 写路径的对账用例转红

## 测什么（接缝）

| 接缝 | 抓什么 | 漏什么 |
| --- | --- | --- |
| `classify(response)`（新增，纯函数） | 四类 outcome 的判定、code/message 透传 | 真实 socket 行为 |
| `HttpBusinessGateway.request`（改动） | 三个 except 分到正确的 outcome | 各 endpoint 的业务语义 |
| 19 个调用点 | 迁移后 `ok`/`code` 判据与原行为一致 | 未覆盖的调用点会被 `grep` 漏掉 |

HTTP 层用 `respx` 已经可用（`pyproject.toml` 里有），无需新依赖。

## 非目标

- 不改 Java 侧（见上表）
- 不加 `requestId` / 幂等键 / 对账端点
- 不改超时值、重试次数、不加熔断
- 不合并 `BusinessGateway` 与 `BusinessEnvelope`

## 风险

`tests/contracts/test_http_contract.py` 的现有白名单**按 `file:line` 定位**调用点
（父任务已因行号漂移红过两次：`92→96`、`121→125`）。本任务会改动 6 个文件、
新增约 40 行，白名单必然再红。两种处理：

- 逐次修行号（延续已知成本）
- 改成按「函数名 + HTTP 方法 + 路径」定位（本任务顺带做掉）

先按前者，若第三次因行号红，再改造白名单并记入父任务 PRD。

## 实施结论

`{"error": True}` 的**网关层**来源只剩 `business_envelope.py`（构造点）与
`business_http.py`（`classify` 的输入）。`grep` 全仓仍有约 29 处字面量，但它们都是
领域层自己的错误 dict（`write_guard.py`、`subject_resolution.py` 等），与 Business 响应无关；
原验收措辞「只剩 collection_state 一处」不准确，以本段为准。

契约测试白名单已从 `file:line` 改为 `(file, method, 源码路径模板)`，行号漂移不再致红。

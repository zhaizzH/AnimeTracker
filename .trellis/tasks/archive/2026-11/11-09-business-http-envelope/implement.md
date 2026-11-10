# 执行计划

每片都保持仓库可运行：`pytest` 全绿才进下一片。回滚点 = 每片结束时的 commit。

## 分片顺序

顺序不是随意的：先让 `classify()` 存在并被测住，再去改 `request()`，
最后才动消费方。反过来会同时改「产出」和「消费」，红了分不清是哪头。

### 片 1：`classify(response)`

- [x] `tests/adapters/test_business_envelope.py` 先写 4 条失败用例：
  超时 dict → `UNKNOWN`、5xx dict → `UNAVAILABLE`、429 → `UNAVAILABLE`、409 → `REJECTED`
- [x] `app/adapters/business_envelope.py` 加 `classify()`，`is_error()` /
      `error_message()` 改为委托它
- [x] 验证：`pytest tests/adapters/test_business_envelope.py -q`

回滚点：`git stash push app/adapters/business_envelope.py` 即可退回。

### 片 2：`request()` 产出信封

- [x] `tests/adapters/test_business_http.py` 用 `respx` 加 4 条：
      200 → `ok`、409 → `REJECTED` + `code=409`、503 → `UNAVAILABLE`、
      `httpx.TimeoutException` → `indeterminate`
- [x] `HttpBusinessGateway.request` 三个 `except` 各造 `BusinessEnvelope`
- [x] `BoundBusinessGateway` 的 6 个转发方法返回类型同步

- [x] 验证：`pytest tests/adapters -q`

### 片 3：`is_error` 消费方（4 处，先易后难）

- [x] `app/rag/authority.py:36`
- [x] `app/rag/entity_resolution.py:46`（连同 `:12` 的包装函数一起决定保留还是删）
- [x] `app/rag/retrieval.py:269`、`:327`
- [x] 验证：`pytest tests/rag -q`

### 片 4：`request` 消费方（19 处）

按文件分批，每批一次 `pytest`：

- [x] `app/agent/tools/subject_catalog.py`（9 处，最大批，先做）
- [x] `app/agent/client/collections.py`（4 处）
- [x] `app/agent/client/actions/collection_progress.py`（2 处 + 直接 `get("error")` 2 处）
- [x] `app/agent/client/actions/wishlist.py`、`collection_state.py`（各 1 处）
- [x] `app/adapters/redis/user_preference.py`（1 处 + 直接 `get("error")` 1 处）
- [x] `app/agent/navigation_emitter.py`（1 处）

写路径额外确认：`wishlist.py` / `collection_progress.py` 收到 `indeterminate` 时
**不许重试**，改为读一次目标状态。

### 片 5：契约测试白名单

- [x] `tests/contracts/test_http_contract.py` 的 `_WILDCARD_ALLOWED` / `_EXEMPTIONS`
      行号同步（片 1-4 会让它们漂）
- [x] 若这是第三次因行号红，改为按「函数名 + HTTP 方法 + 路径」定位，并把改造记入父任务 PRD

### 片 6：收尾

- [x] `pytest -q`（全套，预期 1035 + 新增）
- [x] `ruff check app tests`
- [x] 变异验证两条：
      - 超时分支 outcome 改成 `REJECTED` → 写路径对账用例必须转红
      - `classify()` 把 429 判成 `REJECTED` → 限流用例必须转红
- [x] `grep -rn '{"error": True' app/` 只剩 `collection_state.py`（非 Business 响应）

## 不用做的事

- 不动 `backend/business/`（Java）
- 不加 `requestId`、对账端点、重试策略
- 不改超时值

## 已知成本

`test_http_contract.py` 按 `file:line` 定位调用点。父任务已因行号漂移红过两次，
本任务会改动 6 个文件、约 40 行，大概率再红一次。这是记录在案的成本，不是新问题。

## 实施记录

- 片 1-2 一起做：`classify(response, *, timed_out=False)` 是失败形状的唯一构造点，
  `timed_out` 显式传入（响应体里看不出来，不靠中文文案猜）；`is_error` / `error_message` /
  `items` / `index_version` 都接受信封与原始 dict 两种输入。
- 新增 `payload()` 与 `result_payload()`：前者取载荷，后者转回
  `{"error": True, "code": …, "message": …}`。工具返回值与领域 dict 的形状因此不变。
- 片 3-4：19 个 `.request` 调用点 + 4 处直接 `get("error")` 迁完；
  `health._probe_business` 也用 `is_error()`（否则信封恒真 → 永远 ok）。
- 片 5 改成结构修复：白名单键从 `(file, line)` 改为 `(file, method, 源码路径模板)`。
  这是第三次因行号漂移转红，按 PRD 风险节的处理方案执行。
- 片 6：1060 passed；`ruff check .` 全绿；
  变异验证两条（超时→REJECTED、429→REJECTED）合计 5 条用例转红，已还原。

### 补的两条「信封穿透」用例

替身返回 raw dict 时，`isinstance(result, dict)` 这类判断看不出断裂。新增：
- `test_execute_unwraps_envelope_into_error_dict`（`SetCollectionTypePreviewable` 走真网关 409 信封）
- `test_filter_authoritative_understands_envelopes`（`/batch` 返回 503 信封必须 fail-closed）

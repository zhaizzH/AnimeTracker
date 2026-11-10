# 收尾两笔生命周期技术债

来源：`11-02-business-envelope` 与 `11-02-chat-run-lifecycle` 归档时记录的两条「后续」。
两件都不改行为契约，只把「文档说的」和「代码做的」对齐。

## 1. `RagLookups.evidence` 改必填

### Problem

`app/rag/retrieval.py` 的 `RagLookups.evidence` 有默认值 `None`，于是
`_authoritative_result` 保留了一条 `elif safe:` 分支：**没配 Evidence 时**，
候选只过 authority details 就进了模型上下文。

生产侧两个构造点（`app/rag/use_case.py` 的 `_lookups`、`jobs/indexer/shadow_eval.py`）
都必然传 `api.batch_evidence`，所以该分支不可达——它是「未来有人少传一个参数」时
静默降级的入口，而 ADR 0011 要求 Evidence 是最终权威边界。

### Solution

- `RagLookups.evidence: EvidenceLookup`（去掉 `None` 与默认值）。
- 删掉 `elif safe:` 分支：`safe` 非空就必然 enrich，失败即 fail-closed。
- 测试夹具（`tests/rag/_harness.py`）的 `evidence_lookup` 同步改为必填，
  让「没配 Evidence」在类型层就写不出来。

### 验收

- [x] `grep -n "elif safe" app/rag/retrieval.py` 无输出
- [x] `RagLookups` 构造不传 `evidence` 时 `TypeError`
- [x] `pytest tests/rag -q` 全绿
- [x] 变异：把 `enrich_evidence` 失败后的 `return evidence_unavailable` 改成继续用 `safe`
      → 必须有用例转红

## 2. `RunLifecycle.absorb` 提取

### Problem

`_drive` 里有两条判定只靠 `run.status`：

- 封存后（CANCELLED）只聚合 ANSWER 文本，其余事件丢弃；
- 外来 `END` 帧一律丢弃（唯一生产者是 `_finish`）。

规则写在 `_drive` 的注释里，而生命周期对象只管状态写入。新增收尾路径的人仍可能
再加一条分支。

### Solution

`RunLifecycle.absorb(event) -> AbsorbAction`，返回三种动作：

| 动作 | 何时 | 调用方做什么 |
| --- | --- | --- |
| `DROP` | 已封存且不是 ANSWER；或事件是 END | 什么都不做 |
| `AGGREGATE` | 已封存且是 ANSWER | 只聚合文本（不缓冲、不广播） |
| `DELIVER` | 运行中且不是 END | 缓冲 + 广播 + 记录工具终态 |

### 验收

- [x] `_drive` 里不再有 `if run.status is RunStatus.CANCELLED` 的分支判定
- [x] `pytest tests/agent/test_chat_run_manager.py tests/agent/test_run_lifecycle.py -q` 全绿
- [x] 新增用例：CANCELLED 后 `absorb(ANSWER)` 返回 `AGGREGATE`、`absorb(其他)` 返回 `DROP`
- [x] 变异：`absorb` 对已封存事件一律返回 `DELIVER` → 必须有用例转红

## 非目标

- 不把聚合缓冲搬进生命周期对象（`aggregated` / `used_tools` 仍留在 `_drive`）
- 不改 `buffer_bytes` 截断、TTL、`persist_future` 语义
- 不改 Evidence 的字段映射与校验规则

## 风险

`retrieval.py` 是检索主路径，`runs.py` 是热文件。两片分开提交，每片都要求
`pytest` 全绿再进下一片；两片之间互不依赖，任一片可单独回滚。

## 实施记录

### 片 1：Evidence 必填

- `RagLookups.evidence` 去掉默认值与 `| None`，`_authoritative_result` 的
  `if safe and lookups.evidence is not None:` 改成 `if safe:`，`elif safe:` 整段删除。
- `tests/rag/_harness.py` 的 `evidence_lookup` 同步改为必填，并新增 `stub_evidence(ids)`
  供「不关心 Evidence 字段」的用例显式声明。
- 变异（删掉 `evidence_unavailable` 的返回）→ 10 条用例转红。
- 新增 `test_lookups_require_evidence`：少传参数在构造期就报错。

注：`enrich_evidence` 的完整安全边界（非法 / inactive / NSFW / 重复 subjectId）
仍由既有用例守着，本片没有改它。

### 片 2：absorb

- 新增 `AbsorbAction`（DELIVER / AGGREGATE / DROP）与 `RunLifecycle.absorb(event)`。
- `_drive` 的封存分支与外来 END 过滤改成 `action = run.lifecycle.absorb(event)`，
  聚合缓冲、`used_tools`、`buffer_bytes` 仍留在 `_drive`（非目标）。
- 新增 4 条 absorb 用例；变异（封存后仍 DELIVER）→ 4 条转红。

### 结果

`pytest` 1083 passed；`ruff check .` 全绿。

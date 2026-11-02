# ChatRun 生命周期收成状态机

来源：架构评审候选 #6（[archive/2026-11/11-02-architecture-review](../../archive/2026-11/11-02-architecture-review/prd.md)）。评审结论是「已经是深模块，要动的是接口收窄，不是合并」。

## Problem Statement

`ChatRun` 是 `ChatRunManager` 内部的可变 dataclass，8 个字段全部对外可见，四个文件读它、一个文件写它：

- `run.status` 有 **5 个写点**：`app/chat/runs.py:200, 346, 349, 354, 425`
- 终态 `END` 帧有 **两个生产者**，其中一个把另一个的产出丢掉：
  `streaming.py:164` 产 `END` → `runs.py:326` `continue  # END 由 _finish 统一补` → `runs.py:441-442` 自己再补一个

这条「END 只能由 `_finish` 追加」的规则只写在注释里。任何在 `runs.py` 里新增收尾路径的人，都可能再加一个写点或第二个 END。

## Solution

把合法转移与终态帧归属移进一个私有生命周期对象（`RunLifecycle`，放在 `runs.py` 内或同目录），`ChatRun` 的公开可变字段退化为只读视图：

```python
lifecycle = RunLifecycle(run)
lifecycle.absorb(event)      # 唯一的入事件口：聚合 answer、记录工具终态、封存后丢弃
lifecycle.complete() / .fail(reason) / .cancel() / .seal()
lifecycle.finish()           # 唯一追加 END 的地方
```

`streaming.py` 不再产出 `END`（它产出的那个今天已经被丢弃）。

## 验收

- [ ] `runs.py` 里 `run.status =` 的写点数从 5 降到 1（生命周期对象内部）
- [ ] `AgentEventType.END` 的生产者从 2 处降到 1 处
- [ ] `app/chat/runs.py` 的公开接口不变：`ChatRunManager.start/stop/subscribe/active_for_session/...` 签名与语义一致
- [ ] `tests/agent/test_chat_run_manager.py` 除新增用例外的断言不改仍全绿
- [ ] `tests/api/test_run_api.py` 全绿（该文件模拟 chat 会话而非 SQL，无需改）
- [ ] 变异验证：把 `finish()` 的「已存在 END 就不重复追加」去掉 → 必须有用例转红

## 测什么（接缝）

| 接缝 | 抓什么 | 漏什么 |
| --- | --- | --- |
| `ChatRunManager` 的公开方法（复用，主接缝） | 停止、封存、订阅广播、落库时机 | 转移表本身 |
| `RunLifecycle`（新增，私有） | 合法转移、END 唯一性、封存后事件被丢弃 | 与外部的时序 |

## 非目标

- 不改 `pending_action_collector` / `turn_state` 的 contextvar 纪律
- 不改缓冲上限、TTL、`persist_future` 的等待语义
- 不合并 `ChatService` 与 `ChatRunManager`

## 风险

`runs.py` 是热文件（评审时 7 次提交）。改动期间任何在 `_drive` 里新增分支的并行工作都会冲突。建议先读 `tests/agent/test_chat_run_manager.py`（518 行）确认现有断言边界，再动手。

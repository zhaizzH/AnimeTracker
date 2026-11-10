# ChatRun 生命周期收成状态机 · 技术设计

对应 `prd.md`。目标：把「合法转移」与「终态帧归属」从注释搬进代码，公开接口不变。

## 边界

新增 `RunLifecycle`（私有，放 `app/chat/runs.py` 内，不新建模块）。

它是 `ChatRun.status` 的**唯一**写者，也是 `AgentEventType.END` 的**唯一**生产者。
`ChatRunManager` 保留注册表、广播、落库、投影；`RunLifecycle` 只管「这条 run 现在处于什么状态」与「收尾帧怎么发」。

```
ChatRunManager          RunLifecycle
  start()        ──>      absorb(event)      每个入事件
  stop()         ──>      cancel()           用户声明不要了
  _drive 正常结束 ──>      complete()         流自己走完
  _drive 异常     ──>      fail()             底层抛错
  finally        ──>      finish()           唯一追加 END
```

## 状态机

| 当前 | 事件 | 下一状态 | 触发点 |
| --- | --- | --- | --- |
| RUNNING | `complete()` | DONE | `_drive` 事件流耗尽且无 error 帧 |
| RUNNING | `fail()` | FAILED | `_drive` 捕获异常，或收到 `STATUS state=error` |
| RUNNING | `cancel()` | CANCELLED | `stop()`、`shutdown()` 的 task.cancel |
| DONE / FAILED / CANCELLED | 任意转移 | 保持 | 幂等：第二次调用不改状态 |
| SEALED（CANCELLED 后） | `absorb(event)` | 只聚合 ANSWER 文本 | 封存语义（D6） |

`ChatRun.status` 的 5 个写点收敛为 1 个：`RunLifecycle._transition()`。
`_finish` 里「RUNNING 时补成 DONE」的兜底删除——`_drive` 的三条出口各自显式调用对应方法。

## 终态帧

- `streaming.py` 不再产出 `END`（它产的那个今天就被 `runs.py:326` 丢弃）。
- `runs.py:321/326` 两个 END 分支删除。
- `finish()` 保留现有规则：缓冲末尾已有 END 就不重复追加；CANCELLED 时先合成未闭合工具的
  `state=end, result=aborted`，再补 END。
- 顺序：`finish()` → `_broadcast(run, None)` 关闭订阅者，保持今天的收尾顺序。

## 接口

`ChatRunManager` 的公开面完全不变：`start` / `stop` / `subscribe` / `get` / `latest_for_session` /
`active_for_session` / `resolve_session_run` / `shutdown`。`ChatRun` 字段保留（四个文件在读），
但 `status` 只允许经 `RunLifecycle` 改。

## 测试

| 接缝 | 现有用例 | 新增用例 |
| --- | --- | --- |
| `ChatRunManager` 公开方法（主接缝） | `tests/agent/test_chat_run_manager.py` 518 行，除新增外断言不改 | 幂等：`complete()` 两次只追加一个 END |
| `RunLifecycle`（私有） | 无 | 非法转移被拒（DONE → cancel 仍是 DONE）、封存后只收 ANSWER |
| `streaming.py` | `test_streaming.py:39,87` 断言最后一个是 END | 改为断言最后一个不是 END |
| `sse` 消费端 | `tests/contracts/test_sse_contract.py` | 不改 |

变异验证（必须转红）：
1. 去掉 `finish()` 的「已有 END 就不追加」→ 重复 END 用例转红。
2. `absorb()` 去掉封存判断 → 封存后仍追加事件的用例转红。
3. `cancel()` 不置 CANCELLED → `stop()` 相关用例转红。

## 实施顺序

1. 加 `RunLifecycle`（纯逻辑，先只包 `status` 写入），`ChatRunManager` 全部改调它 —— 测试应全绿。
2. 把 END 归属搬进 `finish()`，删 `streaming.py:169` 与 `runs.py:321/326` —— `test_streaming` 要改。
3. 补新增用例 + 三条变异验证。
4. 更新 `tests/agent/test_chat_run_manager.py` 的文档字符串（说明 END 只剩一个来源）。

## 风险与放弃条件

- `runs.py` 是热文件（评审时 7 次提交）。改动期间不要并行改 `_drive`。
- 如果第 1 步做不到「测试全绿」，说明 `_drive` 的出口顺序与状态机假设不一致：
  停下来先补齐 `_drive` 的出口清单，不要为了迁就结构改行为。
- 非目标：不动 `pending_action_collector` / `turn_state` 的 contextvar 纪律、缓冲上限、TTL、
  `persist_future` 的等待语义、`ChatService` 与 `ChatRunManager` 的合并。

## 实施记录（落地情况）

- 第 1-2 步已落地：`RunLifecycle` 收 `status` 写点，`END` 归属 `_finish`。
- 第 3-4 步部分落地：新增 `tests/agent/test_run_lifecycle.py` 与
  `test_stop_then_drive_finish_keeps_single_end`；SSE 契约测试改走 manager 链路。
- `absorb(event)` 未提取：聚合与封存仍在 `_drive`，判据已只读 `run.status`。

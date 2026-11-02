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

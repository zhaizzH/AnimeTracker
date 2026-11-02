"""测试用的 SQLAlchemy session 桩。

比手写桩多两件必须的事：

1. **校验绑定参数**。SQL 里出现的 `:name` 必须在 `params` 里。真库漏传是硬错误，
   而手写桩会静默返回预置行——本仓实际发生过一次（`claim` 拼了 `:job_type` 却没传，
   197 条用例全绿）。
2. **写语句的 rowcount 必须显式给**。默认值会让「围栏是否生效」类断言恒绿：
   桩对所有 UPDATE 都返回 1 或 0 时，SQL 里有没有 `AND updated_at=:lease` 都能通过。

用法：

    session = StubSession(responses={
        "FOR UPDATE SKIP LOCKED": StubResult(rows=[...]),
        "LEASE_EXPIRED": StubResult(rowcount=0),
        "status=:claimed_status": StubResult(rowcount=1),
    })
"""

from __future__ import annotations

import re
from typing import Any, Callable

# `:name` 绑定参数；负向后视排除 `::` 类型转换。
_BIND = re.compile(r"(?<!:):([A-Za-z_][A-Za-z0-9_]*)")
_WRITE_PREFIXES = ("UPDATE", "INSERT", "DELETE", "REPLACE")


class BindParamMissing(AssertionError):
    """SQL 引用了未传入的绑定参数（真库会报缺参，桩必须同样失败）。"""


class StubResult:
    """一条 SQL 的返回值。`rowcount` 对写语句是必填的。

    SQLAlchemy 会按调用方链式取用结果，因此同一个对象要能扮演全部形状：

    | 调用 | 返回 |
    | --- | --- |
    | `.mappings().all()` / `.first()` / `.one()` / `.one_or_none()` | `rows` 里的 dict |
    | `.scalars().all()` | `scalars` 列表 |
    | `.scalar()` | `scalar` |
    | `.rowcount` | 写语句的必填项 |
    | `.lastrowid` | INSERT 后由调用方读取 |

    需要按 SQL 追加路由时用 `StubSession.add_response()`，不要另写一份桩。
    """

    def __init__(
        self,
        *,
        rows: list[dict[str, Any]] | None = None,
        scalars: list[Any] | None = None,
        scalar: Any = None,
        rowcount: int | None = None,
        lastrowid: int | None = None,
    ) -> None:
        self._rows = list(rows or [])
        self._scalars = list(scalars or [])
        self._scalar = scalar
        self.rowcount = rowcount
        self.lastrowid = lastrowid

    def mappings(self) -> "StubResult":
        return self

    def scalars(self) -> "StubResult":
        return self

    def all(self) -> list[Any]:
        return self._scalars if self._scalars else self._rows

    def first(self) -> dict[str, Any] | None:
        return self._rows[0] if self._rows else None

    def one(self) -> dict[str, Any]:
        if not self._rows:
            raise RuntimeError("no row")
        return self._rows[0]

    def one_or_none(self) -> dict[str, Any] | None:
        return self.first()

    def scalar(self) -> Any:
        return self._scalar


class StubSession:
    """按 SQL 片段路由到预置结果，并强制绑定参数与 rowcount 的显式性。"""

    def __init__(
        self,
        *,
        responses: dict[str, StubResult | Callable[[str, dict], StubResult]] | None = None,
        default: StubResult | None = None,
    ) -> None:
        self.calls: list[tuple[str, dict]] = []
        self._responses = responses or {}
        self._default = default
        # 事务计数：worker 用例会断言「一次成功一次提交」「失败要回滚」。
        self.commits = 0
        self.rollbacks = 0

    # ---------------------------------------------------------------- 事务

    def begin(self) -> "StubSession":
        return self

    def __enter__(self) -> "StubSession":
        return self

    def __exit__(self, *args: object) -> bool:
        return False

    def commit(self) -> None:
        self.commits += 1

    def rollback(self) -> None:
        self.rollbacks += 1

    def close(self) -> None:
        pass

    # ---------------------------------------------------------------- 执行

    def execute(self, statement: Any, params: dict | None = None) -> StubResult:
        sql = str(getattr(statement, "text", statement))
        values = dict(params or {})
        self._assert_binds_present(sql, values)
        self.calls.append((sql, values))

        result = self._route(sql, values)
        if sql.lstrip().upper().startswith(_WRITE_PREFIXES) and result.rowcount is None:
            raise AssertionError(
                "写语句的桩结果必须显式给 rowcount：默认值会让围栏类断言恒绿。SQL=" + sql
            )
        return result

    def _route(self, sql: str, params: dict) -> StubResult:
        for pattern, response in self._responses.items():
            if pattern in sql:
                return response(sql, params) if callable(response) else response
        if self._default is not None:
            return self._default
        raise AssertionError(f"没有为该 SQL 配置桩响应：{sql}")

    @staticmethod
    def _assert_binds_present(sql: str, params: dict) -> None:
        missing = sorted({match.group(1) for match in _BIND.finditer(sql)} - set(params))
        if missing:
            raise BindParamMissing(f"SQL 引用了未传入的绑定参数 {missing}：{sql}")

    def add_response(self, pattern: str, result: StubResult) -> "StubSession":
        """追加一条路由；后加的优先级更低（先匹配先返回）。"""
        self._responses[pattern] = result
        return self

    # ---------------------------------------------------------------- 便捷读

    def writes(self) -> list[tuple[str, dict]]:
        return [
            (sql, params)
            for sql, params in self.calls
            if sql.lstrip().upper().startswith(_WRITE_PREFIXES)
        ]

    def sql_containing(self, fragment: str) -> tuple[str, dict]:
        for sql, params in self.calls:
            if fragment in sql:
                return sql, params
        raise AssertionError(f"没有执行过包含 {fragment!r} 的 SQL")

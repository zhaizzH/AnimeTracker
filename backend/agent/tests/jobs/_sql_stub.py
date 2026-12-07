
from __future__ import annotations

import re
from typing import Any, Callable

_BIND = re.compile(r"(?<!:):([A-Za-z_][A-Za-z0-9_]*)")
_WRITE_PREFIXES = ("UPDATE", "INSERT", "DELETE", "REPLACE")

class BindParamMissing(AssertionError):
    pass

class StubResult:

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

    def __init__(
        self,
        *,
        responses: dict[str, StubResult | Callable[[str, dict], StubResult]] | None = None,
        default: StubResult | None = None,
    ) -> None:
        self.calls: list[tuple[str, dict]] = []
        self._responses = responses or {}
        self._default = default
        self.commits = 0
        self.rollbacks = 0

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
        self._responses[pattern] = result
        return self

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

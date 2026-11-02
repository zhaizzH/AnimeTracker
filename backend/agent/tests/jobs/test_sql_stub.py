"""`_sql_stub` 自身的用例。

桩是守卫，守卫本身也要能被证伪：把校验删掉，这里必须红。
"""

from __future__ import annotations

import pytest
from sqlalchemy import text

from tests.jobs._sql_stub import BindParamMissing, StubResult, StubSession


def test_missing_bind_param_is_rejected():
    session = StubSession(responses={"SELECT 1": StubResult(rows=[{"id": 1}])})

    with pytest.raises(BindParamMissing, match="job_type"):
        session.execute(
            text("SELECT * FROM job WHERE type=:job_type AND index_version=:index_version"),
            {"index_version": "v1"},
        )


def test_all_binds_present_passes():
    session = StubSession(responses={"FROM job": StubResult(rows=[{"id": 1}])})

    result = session.execute(
        text("SELECT * FROM job WHERE type=:job_type AND index_version=:index_version"),
        {"job_type": "RAG_INDEX", "index_version": "v1"},
    )

    assert result.mappings().all() == [{"id": 1}]


def test_write_requires_explicit_rowcount():
    session = StubSession(responses={"UPDATE job": StubResult()})

    with pytest.raises(AssertionError, match="rowcount"):
        session.execute(text("UPDATE job SET status='CLAIMED' WHERE id=:id"), {"id": 1})


def test_write_with_explicit_rowcount_passes():
    session = StubSession(responses={"UPDATE job": StubResult(rowcount=0)})

    result = session.execute(text("UPDATE job SET status='CLAIMED' WHERE id=:id"), {"id": 1})

    assert result.rowcount == 0


def test_unknown_sql_fails_loudly():
    session = StubSession()

    with pytest.raises(AssertionError, match="没有为该 SQL 配置桩响应"):
        session.execute(text("SELECT 1"), {})


def test_sql_containing_helper_returns_params():
    session = StubSession(responses={"FOR UPDATE SKIP LOCKED": StubResult(rows=[])})
    session.execute(
        text("SELECT * FROM job WHERE type=:job_type ORDER BY id FOR UPDATE SKIP LOCKED"),
        {"job_type": "SEARCH_INDEX"},
    )

    _, params = session.sql_containing("FOR UPDATE SKIP LOCKED")
    assert params["job_type"] == "SEARCH_INDEX"


# 已知例外：这个假件模拟的是 SQLAlchemy 的 Connection（`Engine.connect()` 返回），
# 不是 Session，也没有 `begin()`；换成 StubSession 会造假一个不存在的接口。
ALLOWED_SESSION_FAKES = {"jobs/indexer/test_shadow_eval.py"}


def test_only_shared_stub_defines_a_sql_session():
    """`tests/` 下只允许 `_sql_stub.py` 定义 SQL 会话桩。

    手写桩会静默放行漏传的绑定参数（发生过一次）与不确定的 rowcount（发生过两次）。
    改用参数名 `statement` 区分 SQL 会话桩与 `execute(self, query, ...)` 这类用例假件。
    """
    import pathlib

    root = pathlib.Path(__file__).resolve().parents[1]
    offenders = []
    for path in sorted(root.rglob("*.py")):
        relative = path.relative_to(root).as_posix()
        # 本文件在文档字符串里引用了这个签名，跳过自身。
        if path.name in ("_sql_stub.py", "test_sql_stub.py") or relative in ALLOWED_SESSION_FAKES:
            continue
        if "def execute(self, statement" in path.read_text(encoding="utf-8"):
            offenders.append(relative)

    assert not offenders, (
        "SQL 会话桩只能用 tests/jobs/_sql_stub.py::StubSession，"
        "需要新能力就往它上面加，不要另写一份：" + "; ".join(offenders)
    )

from __future__ import annotations

import re
from pathlib import Path

import pytest

_SPEC_ROOT = Path(__file__).resolve().parents[4] / ".trellis" / "spec"

_LINK_RE = re.compile(r"\]\((?!https?:|mailto:|#)(?P<target>[^)\s]+)\)")

def _iter_spec_files() -> list[Path]:
    return sorted(_SPEC_ROOT.rglob("*.md"))

def _broken_links() -> list[str]:
    broken: list[str] = []
    for spec in _iter_spec_files():
        for match in _LINK_RE.finditer(spec.read_text(encoding="utf-8")):
            target = match.group("target").split("#", 1)[0].rstrip(".,;)")
            if not target:
                continue
            if not (spec.parent / target).exists():
                where = spec.relative_to(_SPEC_ROOT.parents[1]).as_posix()
                broken.append(f"{where} -> {target}")
    return broken

def test_spec_markdown_links_resolve() -> None:
    spec_files = _iter_spec_files()
    assert spec_files, f"没有找到任何 spec 文件：{_SPEC_ROOT}"

    broken = _broken_links()
    assert not broken, (
        "spec 里的 markdown 链接指向不存在的路径"
        "（任务归档后最常断在这里，记得同步改成 archive/ 下的路径）：\n  "
        + "\n  ".join(broken)
    )

if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))

_LINE_REF_RE = re.compile(r"[A-Za-z0-9_./-]+\.(?:py|ts|tsx|java):\d+")

def test_spec_does_not_cite_line_numbers():
    offenders: list[str] = []
    for spec in _iter_spec_files():
        for lineno, line in enumerate(spec.read_text(encoding="utf-8").splitlines(), 1):
            if _LINE_REF_RE.search(line):
                offenders.append(f"{spec.relative_to(_SPEC_ROOT.parents[1])}:{lineno}: {line.strip()[:100]}")

    assert not offenders, "spec 正文出现行号引用，改用符号名：\n" + "\n".join(offenders)

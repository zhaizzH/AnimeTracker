"""把「测试用例 -> 被测源模块」解析出来，用于判断某条用例是否被本次变异覆盖到。

这是报告正确性的关键：只看文件名会把 `sse.test.ts` 与 `sse.ts` 判成不相干，
把 `files.test.ts`（本次没分到变异）和真正零击杀的用例混为一谈。

解析策略按栈：
- TS/TSX：读相对导入、`@/`（client/admin 根）、`@shared`（shared 包根）。裸 `@shared`
  走 barrel，视为覆盖整个 shared 源码。
- Java：把测试类名映射回测试文件，读 `import top.zhaizz...` 映射到 main 树里的源码。
- Python：把 junit 的 classname 映射回测试文件，读 `from app...`/`import app...`。

任何解析不出的用例一律标 unknown，绝不归入「可删候选」。
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FRONTEND = REPO / "frontend"


def _norm(p: Path) -> str:
    return str(p.resolve()).replace("\\", "/").lower()


def _ts_resolve(base_dir: Path, spec: str, pkg_root: Path | None) -> list[Path]:
    """把一个 import spec 解析成可能命中的源文件列表（按扩展名补全）。"""
    candidates: list[Path] = []
    if spec.startswith("@shared"):
        rest = spec[len("@shared") :].lstrip("/")
        root = FRONTEND / "packages" / "shared" / "src"
        candidates.append(root / rest if rest else root / "index")
    elif spec.startswith("@/"):
        candidates.append(base_dir / spec[2:])
    elif spec.startswith("."):
        candidates.append((base_dir / spec).resolve())
    else:
        return []
    out = []
    for c in list(candidates):
        for suffix in ("", ".ts", ".tsx", "/index.ts", "/index.tsx"):
            p = Path(str(c) + suffix)
            if p.is_file():
                out.append(p)
    return out


def ts_test_imports(test_file: Path) -> list[Path]:
    text = test_file.read_bytes().decode("utf-8", errors="replace")
    specs = re.findall(r"""from\s+['"]([^'"]+)['"]""", text)
    specs += re.findall(r"""import\s*\(\s*['"]([^'"]+)['"]""", text)
    # client/admin 的 `@/` 指向各自 src
    pkg_root = None
    parts = test_file.resolve().parts
    if "client" in parts:
        pkg_root = FRONTEND / "client" / "src"
    elif "admin" in parts:
        pkg_root = FRONTEND / "admin" / "src"
    resolved = []
    for spec in specs:
        if spec.startswith("@/"):
            if pkg_root is None:
                continue
            resolved.extend(_ts_resolve(pkg_root, spec, pkg_root))
        elif spec.startswith("@shared"):
            resolved.extend(_ts_resolve(test_file.parent, spec, None))
        elif spec.startswith("."):
            resolved.extend(_ts_resolve(test_file.parent, spec, None))
    return resolved


def find_ts_test_file(name: str) -> Path | None:
    """报告里的 TS 键前缀是文件名，回到三棵树里找。"""
    for root in (
        FRONTEND / "client" / "src",
        FRONTEND / "admin" / "src",
        FRONTEND / "packages" / "shared" / "src",
    ):
        for p in root.rglob(name):
            return p
    return None


JAVA_PKG_ROOTS = {}


def java_test_file(classname: str) -> Path | None:
    package, _, cls = classname.rpartition(".")
    if not package:
        return None
    for module in (
        "admin",
        "agent",
        "app",
        "auth",
        "client",
        "infrastructure",
        "log",
        "pojo",
    ):
        path = (
            REPO
            / "backend"
            / "business"
            / module
            / "src"
            / "test"
            / "java"
            / Path(*package.split("."))
            / f"{cls}.java"
        )
        if path.is_file():
            return path
    # securitytest 这类没有包路径落盘的也兜一下
    for p in (REPO / "backend").rglob(f"{cls}.java"):
        if "src/test" in p.as_posix():
            return p
    return None


def java_imports(classname: str) -> list[Path]:
    test_file = java_test_file(classname)
    if not test_file:
        return []
    text = test_file.read_bytes().decode("utf-8", errors="replace")
    out = []
    for imp in re.findall(r"^\s*import\s+(?:static\s+)?(top\.zhaizz\.[\w.]+)", text, re.M):
        rel = Path(*imp.split(".")).with_suffix(".java")
        for module in (
            "admin",
            "agent",
            "app",
            "auth",
            "client",
            "infrastructure",
            "log",
            "pojo",
            "common",
        ):
            p = REPO / "backend" / "business" / module / "src" / "main" / "java" / rel
            if p.is_file():
                out.append(p)
                break
    return out


def py_imports(classname: str) -> list[Path]:
    """classname 形如 tests.agent.test_write_guard 或 tests.test_x。"""
    parts = classname.split(".")
    # 去掉结尾的 Test 类名（junit 里 classname 是模块点类名，pytest 里是文件路径点类名）
    module_parts = parts
    if classname.endswith("Test"):
        module_parts = parts[:-1]
    test_path = None
    agent_root = REPO / "backend" / "agent"
    for i in range(len(module_parts), 0, -1):
        candidate = agent_root / Path(*module_parts[:i]).with_suffix(".py")
        if candidate.is_file():
            test_path = candidate
            module_parts = module_parts[:i]
            break
    if test_path is None:
        for p in (agent_root / "tests").rglob("test_*.py"):
            if p.stem in classname:
                test_path = p
                break
    if test_path is None:
        return []
    text = test_path.read_bytes().decode("utf-8", errors="replace")
    out = []
    for imp in re.findall(r"^\s*from\s+(app[\w.]*)\s+import", text, re.M):
        out.extend(_py_module_paths(agent_root, imp))
    for imp in re.findall(r"^\s*import\s+(app[\w.]*)", text, re.M):
        out.extend(_py_module_paths(agent_root, imp))
    return out


def _py_module_paths(agent_root: Path, dotted: str) -> list[Path]:
    rel = Path(*dotted.split("."))
    out = []
    for cand in (
        agent_root / rel.with_suffix(".py"),
        agent_root / rel / "__init__.py",
    ):
        if cand.is_file():
            out.append(cand)
    return out


def build_coverage_map(reports: list[dict]) -> dict[str, dict[str, object]]:
    """返回 {label: {"mutated": set, "case_modules": {case: set|None}}}"""
    result = {}
    for report in reports:
        label = report["label"]
        mutated = {
            _norm(REPO / m["file"])
            for m in report["mutants"]
            if m["outcome"] != "invalid"
        }
        case_modules = {}
        stack = label.split("-")[0]
        for case in report["kills"]:
            if stack == "ts":
                fname = case.split("::", 1)[0]
                tf = find_ts_test_file(fname)
                mods = ts_test_imports(tf) if tf else []
            elif stack == "java":
                classname = case.split("::", 1)[0]
                mods = java_imports(classname)
            else:
                classname = case.split("::", 1)[0]
                mods = py_imports(classname)
            if not mods:
                case_modules[case] = None  # unknown
            else:
                case_modules[case] = {_norm(p) for p in mods}
        result[label] = {"mutated": mutated, "case_modules": case_modules}
    return result


def measured(case: str, info: dict) -> bool | None:
    mods = info["case_modules"].get(case, None)
    if mods is None:
        return None
    return bool(mods & info["mutated"])


if __name__ == "__main__":
    reports = [
        json.loads(p.read_text(encoding="utf-8"))
        for p in sorted((REPO / ".tmp-mut").glob("contribution-*.json"))
    ]
    cov = build_coverage_map(reports)
    for label, info in cov.items():
        unknown = sum(1 for v in info["case_modules"].values() if v is None)
        print(f"{label}: cases={len(info['case_modules'])} unknown={unknown} mutated={len(info['mutated'])}")

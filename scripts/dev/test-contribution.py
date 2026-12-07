"""变异测试驱动的单元测试贡献率统计。

贡献率 = 该测试拦截了多少次人工注入的代码变异。每条可被它杀死的变异，
代表一类它真正能抓住的回归；「唯一击杀」= 只有它变红、同包其他测试全放过，
用来区分高贡献用例与被其他测试完全覆盖的冗余用例。

为什么以变异为基础而不是 git 历史：2026-12-07 的 strip-comments 批量重写
把几乎每个测试文件的最后修改日与提交数都污染成同一天（实测 60/69 前端文件），
git 统计无法区分「真实修复频繁」与「被整批格式化」。

还原策略沿用 scripts/dev/mutate.py 的字节级 finally 还原：任何情况下都不把
变异留在工作区，运行前后 git status 应保持不变。

用法::

    python scripts/dev/test-contribution.py --stack ts --package shared --max-total 20
    python scripts/dev/test-contribution.py --stack java --module pojo --max-total 12
    python scripts/dev/test-contribution.py --stack py --max-total 20

输出：.tmp-mut/contribution-<label>.json
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / ".tmp-mut"

JAVA_ARTIFACTS = {
    "admin": "animetracker-admin",
    "agent": "animetracker-agent",
    "app": "animetracker-app",
    "auth": "animetracker-auth",
    "client": "animetracker-client",
    "infrastructure": "animetracker-infrastructure",
    "log": "animetracker-log",
    "pojo": "animetracker-pojo",
}

JAVA_OPERATORS = [
    (r"== ", "!= ", "eq-flip"),
    (r"!= ", "== ", "neq-flip"),
    (r"&& ", "|| ", "and-flip"),
    (r"\|\| ", "&& ", "or-flip"),
    (r"< ", ">= ", "lt-flip"),
    (r">= ", "< ", "gte-flip"),
    (r"> ", "<= ", "gt-flip"),
    (r"<= ", "> ", "lte-flip"),
    (r"\btrue\b", "false", "true-flip"),
    (r"\bfalse\b", "true", "false-flip"),
    (r" \+ ", " - ", "plus-flip"),
    (r" - ", " + ", "minus-flip"),
]


def source_files(stack: str, target: str) -> list[Path]:
    if stack == "ts":
        if target == "shared":
            base = REPO / "frontend" / "packages" / "shared" / "src"
        elif target == "client":
            base = REPO / "frontend" / "client" / "src"
        else:
            base = REPO / "frontend" / "admin" / "src"
        return sorted(
            p
            for p in base.rglob("*")
            if p.suffix in (".ts", ".tsx")
            and ".test." not in p.name
            and "/ui/" not in p.as_posix()
            and p.name not in ("setup.ts", "vite-env.d.ts")
        )
    if stack == "java":
        base = REPO / "backend" / "business" / target / "src" / "main" / "java"
        return sorted(p for p in base.rglob("*.java") if "package-info" not in p.name)
    if stack == "py":
        base = REPO / "backend" / "agent" / "app"
        return sorted(p for p in base.rglob("*.py") if "__pycache__" not in p.parts)
    raise ValueError(stack)


def ts_candidates(path: Path, index: int) -> list[dict]:
    script = REPO / "scripts" / "dev" / "_mutants_ts.cjs"
    proc = subprocess.run(
        ["node", str(script), str(path)],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return []
    raw = json.loads(proc.stdout)
    return [
        {
            "file": path,
            "op": item["op"],
            "start": item["startByte"],
            "end": item["endByte"],
            "replacement": item["replacement"],
            "line": item["line"],
            "text": item["text"],
            "index": index,
        }
        for item in raw
    ]


def ast_candidates(path: Path, index: int) -> list[dict]:
    script = REPO / "scripts" / "dev" / "_mutants_py.py"
    venv_py = REPO / "backend" / "agent" / ".venv" / "Scripts" / "python.exe"
    python = str(venv_py) if venv_py.exists() else sys.executable
    proc = subprocess.run(
        [python, str(script), str(path)],
        cwd=REPO,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return []
    raw = json.loads(proc.stdout)
    return [
        {
            "file": path,
            "op": item["op"],
            "start": item["startByte"],
            "end": item["endByte"],
            "replacement": item["replacement"],
            "line": item["line"],
            "text": item["text"],
            "index": index,
        }
        for item in raw
    ]


def java_candidates(path: Path, index: int) -> list[dict]:
    data = path.read_bytes()
    text = data.decode("utf-8")
    out = []
    for line in text.splitlines():
        if not line.strip() or len(line) > 400:
            continue
        if text.count(line) != 1:
            continue
        for pattern, repl, name in JAVA_OPERATORS:
            new_line, n = re.subn(pattern, repl, line, count=1)
            if n == 0 or new_line == line:
                continue
            start = data.find(line.encode("utf-8"))
            out.append(
                {
                    "file": path,
                    "op": name,
                    "start": start,
                    "end": start + len(line.encode("utf-8")),
                    "replacement": new_line,
                    "line": None,
                    "text": line.strip(),
                    "index": index,
                }
            )
            break
    return out


def select_mutants(candidates_per_file: list[list[dict]], max_per_file: int, max_total: int):
    selected = []
    for cands in candidates_per_file:
        seen_ops = set()
        picked = 0
        for c in cands:
            if c["op"] in seen_ops:
                continue
            selected.append(c)
            seen_ops.add(c["op"])
            picked += 1
            if picked >= max_per_file:
                break
    if len(selected) > max_total:
        step = len(selected) / max_total
        selected = [selected[int(i * step)] for i in range(max_total)]
    return selected


def executable(name: str) -> str:
    """把 ``npx``/``mvn`` 折成绝对路径。

    Windows 上它们是 ``.cmd`` 包装而不是 PE 可执行文件，交给 CreateProcess
    会报 ``WinError 2``。``shutil.which`` 按 PATHEXT 解出 ``npx.CMD``。
    """
    return shutil.which(name) or name


def apply_mutation(path: Path, mutant: dict) -> bytes:
    data = path.read_bytes()
    mutated = data[: mutant["start"]] + mutant["replacement"].encode("utf-8") + data[mutant["end"] :]
    path.write_bytes(mutated)
    return data


def restore(path: Path, original: bytes) -> None:
    path.write_bytes(original)


def run_ts(root: str, output_file: Path) -> tuple[int, str]:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.unlink(missing_ok=True)
    cmd = [
        executable("npx"),
        "--no-install",
        "vitest",
        "run",
        f"--root={root}",
        "--reporter=json",
        f"--outputFile={output_file}",
    ]
    proc = subprocess.run(cmd, cwd=REPO / "frontend", capture_output=True, text=True)
    return proc.returncode, (proc.stderr or "") + (proc.stdout or "")


def parse_ts(output_file: Path) -> tuple[dict[str, str], dict[str, str]]:
    if not output_file.exists():
        return {}, {}
    try:
        data = json.loads(output_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}, {}
    cases, files = {}, {}
    for file_result in data.get("testResults", []):
        fname = Path(file_result.get("name", "")).name
        for a in file_result.get("assertionResults", []):
            name = a.get("fullName") or a.get("title") or "?"
            key = f"{fname}::{name}"
            cases[key] = a.get("status", "unknown")
            files[key] = fname
    return cases, files


def run_java(module: str) -> tuple[int, str, Path]:
    report_dir = REPO / "backend" / "business" / module / "target" / "surefire-reports"
    if report_dir.exists():
        shutil.rmtree(report_dir)
    artifact = JAVA_ARTIFACTS[module]
    # 不加 -am：依赖模块已由基线运行 `mvn install` 过一次，单模块 test 从 30s
    # 降到 9s。若依赖桩过期，基线会因为编译/装配失败而先报出来（脚本会拒绝继续）。
    cmd = [executable("mvn"), "-o", "-q", "-pl", f":{artifact}", "test"]
    proc = subprocess.run(
        cmd,
        cwd=REPO / "backend" / "business",
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, (proc.stderr or "") + (proc.stdout or ""), report_dir


def parse_java(report_dir: Path) -> tuple[dict[str, str], dict[str, str]]:
    import xml.etree.ElementTree as ET

    cases, files = {}, {}
    if not report_dir.exists():
        return {}, {}
    for xml in report_dir.glob("TEST-*.xml"):
        try:
            root = ET.parse(xml).getroot()
        except ET.ParseError:
            continue
        classname = root.get("name", xml.stem)
        for tc in root.iter("testcase"):
            name = tc.get("name", "?")
            key = f"{classname}::{name}"
            bad = any(child.tag in ("failure", "error") for child in tc)
            cases[key] = "failed" if bad else "passed"
            files[key] = classname
    return cases, files


def run_py(output_file: Path) -> tuple[int, str]:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.unlink(missing_ok=True)
    venv_py = REPO / "backend" / "agent" / ".venv" / "Scripts" / "python.exe"
    python = str(venv_py) if venv_py.exists() else sys.executable
    cmd = [
        python,
        "-m",
        "pytest",
        "tests",
        "-q",
        f"--junitxml={output_file}",
        "-p",
        "no:cacheprovider",
    ]
    proc = subprocess.run(cmd, cwd=REPO / "backend" / "agent", capture_output=True, text=True)
    return proc.returncode, (proc.stderr or "") + (proc.stdout or "")


def parse_py(output_file: Path) -> tuple[dict[str, str], dict[str, str]]:
    import xml.etree.ElementTree as ET

    if not output_file.exists():
        return {}, {}
    try:
        root = ET.parse(output_file).getroot()
    except ET.ParseError:
        return {}, {}
    cases, files = {}, {}
    for tc in root.iter("testcase"):
        cls = tc.get("classname", "?")
        name = tc.get("name", "?")
        key = f"{cls}::{name}"
        bad = any(child.tag in ("failure", "error") for child in tc)
        cases[key] = "failed" if bad else "passed"
        files[key] = cls
    return cases, files


def run_suite(stack: str, target: str) -> tuple[int, str, dict[str, str], dict[str, str]]:
    if stack == "ts":
        rc, out = run_ts(target, OUT_DIR / f"ts-{target}-report.json")
        cases, files = parse_ts(OUT_DIR / f"ts-{target}-report.json")
        return rc, out, cases, files
    if stack == "java":
        rc, out, report_dir = run_java(target)
        cases, files = parse_java(report_dir)
        return rc, out, cases, files
    rc, out = run_py(OUT_DIR / "py-report.xml")
    cases, files = parse_py(OUT_DIR / "py-report.xml")
    return rc, out, cases, files


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="变异测试驱动的测试贡献率统计")
    parser.add_argument("--stack", required=True, choices=["ts", "java", "py"])
    parser.add_argument("--package", default="shared", help="ts: shared|client|admin")
    parser.add_argument("--module", default="pojo", help="java 模块名")
    parser.add_argument("--max-per-file", type=int, default=2)
    parser.add_argument("--max-total", type=int, default=20)
    args = parser.parse_args(argv)

    OUT_DIR.mkdir(exist_ok=True)
    if args.stack == "ts":
        target = args.package
        root = {"shared": "packages/shared", "client": "client", "admin": "admin"}[target]
        label = f"ts-{target}"
    elif args.stack == "java":
        target = args.module
        root = target
        label = f"java-{target}"
    else:
        target = "agent"
        root = target
        label = "py-agent"

    print(f"[contrib] 基线运行 {label} …", flush=True)
    rc, out, baseline, files = run_suite(args.stack, root)
    if not baseline:
        print(f"[contrib] 基线未解析到用例，退出。输出片段:\n{out[-2000:]}")
        return 1
    red = [k for k, v in baseline.items() if v != "passed"]
    if red:
        print(f"[contrib] 基线 {len(red)} 条非绿，先修好再测。示例: {red[:5]}")
        return 1
    print(f"[contrib] 基线 {len(baseline)} 条全绿", flush=True)

    # 建立 用例 -> 所属测试文件，用于按文件聚合
    test_files = set(files.values())

    candidate_groups = []
    for path in source_files(args.stack, target):
        if args.stack == "ts":
            cands = ts_candidates(path, len(candidate_groups))
        elif args.stack == "py":
            cands = ast_candidates(path, len(candidate_groups))
        else:
            cands = java_candidates(path, len(candidate_groups))
        if cands:
            candidate_groups.append(cands)

    mutants = select_mutants(candidate_groups, args.max_per_file, args.max_total)
    if not mutants:
        print("[contrib] 没有生成任何变异")
        return 1
    print(f"[contrib] 生成 {len(mutants)} 条变异，覆盖 {len({str(m['file']) for m in mutants})} 个源文件", flush=True)

    kills: dict[str, int] = {k: 0 for k in baseline}
    unique_kills: dict[str, int] = {k: 0 for k in baseline}
    mutant_log = []

    for idx, mutant in enumerate(mutants, 1):
        path: Path = mutant["file"]
        original = apply_mutation(path, mutant)
        started = time.time()
        try:
            rc, out, cases, _ = run_suite(args.stack, root)
        finally:
            restore(path, original)
        elapsed = time.time() - started

        if len(cases) < max(1, int(len(baseline) * 0.5)):
            mutant_log.append(
                {
                    "n": idx,
                    "file": str(path.relative_to(REPO)),
                    "op": mutant["op"],
                    "text": mutant["text"],
                    "replacement": mutant["replacement"],
                    "outcome": "invalid",
                    "killers": [],
                    "elapsed_s": round(elapsed, 1),
                }
            )
            print(f"[contrib] {idx}/{len(mutants)} INVALID(用例骤降 {len(cases)}) {path.name} {elapsed:.1f}s", flush=True)
            continue

        failed = [k for k, v in cases.items() if v != "passed" and k in baseline]
        for k in failed:
            kills[k] += 1
        if len(failed) == 1:
            unique_kills[failed[0]] += 1
        mutant_log.append(
            {
                "n": idx,
                "file": str(path.relative_to(REPO)),
                "op": mutant["op"],
                "text": mutant["text"],
                "replacement": mutant["replacement"],
                "outcome": "killed" if failed else "survived",
                "killers": failed,
                "elapsed_s": round(elapsed, 1),
            }
        )
        print(
            f"[contrib] {idx}/{len(mutants)} {'KILLED' if failed else 'SURVIVED'} "
            f"killers={len(failed)} {path.name}[{mutant['op']}] {elapsed:.1f}s",
            flush=True,
        )

    valid = [m for m in mutant_log if m["outcome"] != "invalid"]
    report = {
        "label": label,
        "baseline_green": len(baseline),
        "mutants_total": len(mutants),
        "mutants_valid": len(valid),
        "mutants_survived": sum(1 for m in valid if m["outcome"] == "survived"),
        "kills": kills,
        "unique_kills": unique_kills,
        "kills_by_file": {
            f: sum(kills[k] for k in baseline if files.get(k) == f) for f in test_files
        },
        "unique_by_file": {
            f: sum(unique_kills[k] for k in baseline if files.get(k) == f) for f in test_files
        },
        "mutants": mutant_log,
    }
    report_path = OUT_DIR / f"contribution-{label}.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[contrib] 报告写入 {report_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

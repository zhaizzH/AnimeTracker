"""对指定源文件做「密集变异」：一个文件的所有变异逐条跑，精确归因每个测试。

与 test-contribution.py 的稀疏采样相反：密集模式不跨文件抽样，而是盯住一个
源文件把它的全部可变异点跑完。用于验证稀疏扫描给出的「零击杀」结论是否成立——
若密集模式下该文件仍无人杀，才是真冗余。

用法::

    python scripts/dev/dense-contribution.py --stack ts --file frontend/packages/shared/src/sse.ts
    python scripts/dev/dense-contribution.py --stack py --file backend/agent/app/agent/candidate_matcher.py
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / ".tmp-mut"

spec = importlib.util.spec_from_file_location(
    "tc", REPO / "scripts" / "dev" / "test-contribution.py"
)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)


def candidates_for(stack: str, path: Path) -> list[dict]:
    if stack == "ts":
        return tc.ts_candidates(path, 0)
    if stack == "py":
        return tc.ast_candidates(path, 0)
    return tc.java_candidates(path, 0)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stack", required=True, choices=["ts", "java", "py"])
    parser.add_argument("--file", required=True)
    parser.add_argument("--root", help="ts 的 vitest root，如 packages/shared")
    parser.add_argument("--module", help="java 模块名")
    args = parser.parse_args(argv)

    path = (REPO / args.file).resolve()
    if not path.is_file():
        print(f"文件不存在: {path}")
        return 1

    if args.stack == "ts":
        root = args.root or "packages/shared"
    elif args.stack == "java":
        root = args.module or "client"
    else:
        root = "agent"

    print(f"[dense] 基线 {args.stack}:{root} …", flush=True)
    _, out, baseline, _ = tc.run_suite(args.stack, root)
    if not baseline:
        print(f"基线无用例:\n{out[-1500:]}")
        return 1
    red = [k for k, v in baseline.items() if v != "passed"]
    if red:
        print(f"基线有 {len(red)} 条非绿，退出")
        return 1
    print(f"[dense] 基线 {len(baseline)} 条全绿", flush=True)

    candidates = candidates_for(args.stack, path)
    print(f"[dense] {path.name}: {len(candidates)} 条变异", flush=True)

    killed_by = {k: [] for k in baseline}
    survivors = []
    for idx, cand in enumerate(candidates, 1):
        original = tc.apply_mutation(path, cand)
        try:
            _, _, cases, _ = tc.run_suite(args.stack, root)
        finally:
            tc.restore(path, original)
        if len(cases) < max(1, int(len(baseline) * 0.5)):
            print(f"[dense] {idx}/{len(candidates)} INVALID {cand['op']}", flush=True)
            continue
        failed = [k for k, v in cases.items() if v != "passed" and k in baseline]
        if failed:
            for k in failed:
                killed_by[k].append(f"{cand['op']}@L{cand['line']}")
        else:
            survivors.append(f"{cand['op']}@L{cand['line']}")
        print(
            f"[dense] {idx}/{len(candidates)} {'KILLED' if failed else 'SURVIVED'} "
            f"killers={len(failed)} {cand['op']}@L{cand['line']}",
            flush=True,
        )

    nonzero = {k: v for k, v in killed_by.items() if v}
    report = {
        "stack": args.stack,
        "file": str(path.relative_to(REPO)),
        "baseline": len(baseline),
        "mutants": len(candidates),
        "survivors": survivors,
        "killers": nonzero,
        "zero_kill_cases": sorted(k for k, v in killed_by.items() if not v),
    }
    out_path = OUT_DIR / f"dense-{args.stack}-{path.stem}.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[dense] 报告 {out_path}", flush=True)
    print(f"[dense] 存活变异 {len(survivors)}/{len(candidates)}")
    print(f"[dense] 击杀该文件变异的用例 {len(nonzero)} 条")
    for case, ops in sorted(nonzero.items(), key=lambda kv: -len(kv[1])):
        print(f"  {len(ops):3d}  {case}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

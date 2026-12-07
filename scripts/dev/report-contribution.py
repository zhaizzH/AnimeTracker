"""把 .tmp-mut/contribution-*.json 汇总成测试贡献率报告，并给出清理候选分级。

关键判据：一个测试「0 击杀」只有在它 import 的源模块**确实生成过变异**时才算
低贡献。`import_graph.py` 负责把每个用例映射到它实际被测的源码；映射不到的一律
归 unknown，**绝不**进入「可删候选」。

用法::

    python scripts/dev/report-contribution.py
    python scripts/dev/report-contribution.py --json out.json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / ".tmp-mut"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from import_graph import build_coverage_map, measured  # noqa: E402

PACKAGE_ORDER = ["ts-shared", "ts-client", "ts-admin", "java-client", "java-agent", "java-pojo", "java-auth", "java-log", "java-infrastructure", "py-agent"]


def load_reports() -> list[dict]:
    reports = []
    for path in sorted(OUT_DIR.glob("contribution-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("mutants_total", 0) == 0:
            continue
        reports.append(data)
    reports.sort(key=lambda r: PACKAGE_ORDER.index(r["label"]) if r["label"] in PACKAGE_ORDER else 99)
    return reports


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", help="把机器可读汇总写到这个路径")
    args = parser.parse_args(argv)

    reports = load_reports()
    if not reports:
        print("没有找到 .tmp-mut/contribution-*.json，先跑 test-contribution.py")
        return 1

    coverage = build_coverage_map(reports)

    total_cases = sum(r["baseline_green"] for r in reports)
    total_mutants = sum(r["mutants_valid"] for r in reports)
    total_survived = sum(r["mutants_survived"] for r in reports)
    total_killed = total_mutants - total_survived

    lines = []
    lines.append("# 单元测试贡献率（变异测试实测）\n")
    lines.append(
        f"基线用例 **{total_cases}** 条；有效变异 **{total_mutants}** 条，"
        f"杀死 **{total_killed}** 条，存活 **{total_survived}** 条。\n"
    )
    lines.append(
        "贡献率 = 该用例杀死的变异数。变异 = 代码里一处真实行为被反转"
        "（`===`→`!==`、`&&`→`||`、`true`→`false`、删 `!` 等）。"
        "杀得越多，说明它真正抓住的回归类型越多；唯一击杀 = 只有它能杀。\n"
    )

    package_rows = []
    candidates_a, candidates_b, candidates_unknown = [], [], []

    for r in reports:
        label = r["label"]
        info = coverage[label]
        killed_by = defaultdict(list)
        for m in r["mutants"]:
            if m["outcome"] != "killed":
                continue
            for killer in m["killers"]:
                killed_by[killer].append(m)

        zero_measured, zero_unmeasured, unknown = [], [], []
        for case in r["kills"]:
            if r["kills"][case] != 0:
                continue
            state = measured(case, info)
            if state is True:
                zero_measured.append(case)
            elif state is False:
                zero_unmeasured.append(case)
            else:
                unknown.append(case)

        candidates_a += [(label, c) for c in zero_measured]
        candidates_b += [(label, c) for c in zero_unmeasured]
        candidates_unknown += [(label, c) for c in unknown]

        package_rows.append(
            {
                "label": label,
                "baseline": r["baseline_green"],
                "valid_mutants": r["mutants_valid"],
                "survived": r["mutants_survived"],
                "killed": r["mutants_valid"] - r["mutants_survived"],
                "zero_measured": zero_measured,
                "zero_unmeasured": zero_unmeasured,
                "unknown": unknown,
                "kills_by_file": r["kills_by_file"],
                "unique_by_file": r.get(
                    "unique_by_file",
                    {
                        f: sum(
                            r["unique_kills"][k]
                            for k in r["kills"]
                            if k.startswith(f + "::")
                        )
                        for f in r.get("kills_by_file", {})
                    },
                ),
                "kills": r["kills"],
                "unique": r["unique_kills"],
                "mutants": r["mutants"],
            }
        )

    lines.append("## 总览\n")
    lines.append(
        "| 包 | 用例 | 实跑变异代码的用例 | 变异 | 杀死 | 存活 | 存活率 | 0击杀已测 | 0击杀未测 | 解析不出 |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for p in package_rows:
        rate = f"{p['survived'] / p['valid_mutants']:.0%}" if p["valid_mutants"] else "—"
        case_mods = coverage[p["label"]]["case_modules"]
        mutated = coverage[p["label"]]["mutated"]
        ran = sum(1 for m in case_mods.values() if m and (m & mutated))
        lines.append(
            f"| {p['label']} | {p['baseline']} | {ran} | {p['valid_mutants']} | {p['killed']} "
            f"| {p['survived']} | {rate} | {len(p['zero_measured'])} | {len(p['zero_unmeasured'])} "
            f"| {len(p['unknown'])} |"
        )
    lines.append("")
    lines.append(
        "> 「实跑变异代码的用例」= import 了被注入变异的源模块的用例数。这一列为 0 的包"
        "（如 java-auth、java-client），其「0 击杀」全是未测量，**一律不能删**。\n"
    )
    lines.append(
        "> 采样限制：本次每个源文件只注入 1–3 条变异（全量变异空间：ts-shared 236 条、"
        "java-client 463 条、py-agent 1129 条）。稀疏采样会**高估**冗余——实测 sse.ts 密集"
        "变异后，稀疏扫描判为「零击杀」的 14 条用例全部至少杀掉 1 个变异。因此下文 A 类"
        "只是「删除候选」，不是「确认冗余」；每条都需对该模块做密集变异复核后才能删。\n"
    )

    lines.append("## 按测试文件（击杀 / 唯一击杀）\n")
    for p in package_rows:
        lines.append(f"### {p['label']}\n")
        lines.append("| 击杀 | 唯一击杀 | 测试文件 |")
        lines.append("|---:|---:|---|")
        for f, k in sorted(p["kills_by_file"].items(), key=lambda kv: (-kv[1], kv[0])):
            lines.append(f"| {k} | {p['unique_by_file'].get(f, 0)} | `{f}` |")
        lines.append("")

    lines.append("## 清理候选\n")
    lines.append("### A. 已测量且 0 击杀 —— 真冗余（该用例 import 的模块被变异过，却没被它杀掉）\n")
    if candidates_a:
        for label, case in candidates_a:
            lines.append(f"- `{label}` / `{case}`")
    else:
        lines.append("- 无。\n")
    lines.append("")
    lines.append("### B. 未测量 —— 不能删（对应模块本次没有生成变异）\n")
    if candidates_b:
        for label, case in candidates_b:
            lines.append(f"- `{label}` / `{case}`")
    else:
        lines.append("- 无。")
    lines.append("")
    lines.append("### C. 解析不出 —— 人工复核，默认保留\n")
    lines.append(f"- 共 {len(candidates_unknown)} 条。主要来自 Java 测试用 mock/匿名类、")
    lines.append("  Python 测试只 import conftest fixture。这类测试往往测的是行为契约，")
    lines.append("  本次变异器不一定覆盖到，删除前必须人工确认。")

    text = "\n".join(lines) + "\n"
    (OUT_DIR / "contribution-report.md").write_text(text, encoding="utf-8")
    print(text)

    if args.json:
        Path(args.json).write_text(
            json.dumps(package_rows, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

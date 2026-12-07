#!/usr/bin/env python3
"""删除 TS/TSX 文件中的注释，保留 lint 指令。

用法：
    python scripts/dev/strip_ts_comments.py <path>... --dry-run
    python scripts/dev/strip_ts_comments.py <path>... --write

保留：`eslint-disable` 系列（含块注释形式）与 `@ts-expect-error` /
`@ts-ignore` / `@ts-nocheck` / `/// <reference` 三斜线指令。

为什么不用正则：TS 有模板字符串，反引号内的 `${…}` 可以嵌套任意表达式，
表达式里又能出现 `//` 和 `/*`（如 URL 字符串）。必须逐字符扫描并维护
状态栈，见 design.md D1。
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

KEEP_DIRECTIVE = re.compile(
    r"eslint-disable|@ts-expect-error|@ts-ignore|@ts-nocheck|///\s*<reference"
)
SKIP_PARTS = {"node_modules", "dist", "build", ".git", "coverage"}


def strip_ts(src: str) -> str:
    out: list[str] = []
    i, n = 0, len(src)
    # 模板态里每遇 ${ 记一次；表达式结束时回到模板态
    stack: list[str] = []          # 'tpl' 表示在模板字符串里等待 ${ 结束
    brace_depth = 0
    state = "code"                  # code | str | tpl
    quote = ""
    esc = False

    while i < n:
        c = src[i]
        two = src[i : i + 2]

        if state == "str":
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                state = "code"
            i += 1
            continue

        if state == "tpl":
            if esc:
                esc = False
                out.append(c)
                i += 1
                continue
            if c == "\\":
                esc = True
                out.append(c)
                i += 1
                continue
            if two == "${":
                out.append(two)
                stack.append("tpl")
                brace_depth = 0
                state = "code"
                i += 2
                continue
            if c == "`":
                state = "code"
                out.append(c)
                i += 1
                continue
            out.append(c)
            i += 1
            continue

        # ---- code 态 ----
        if two == "//":
            # 保留指令型行注释
            line_end = src.find("\n", i)
            if line_end == -1:
                line_end = n
            comment = src[i:line_end]
            if KEEP_DIRECTIVE.search(comment):
                out.append(comment)
            i = line_end
            continue
        if two == "/*":
            end = src.find("*/", i + 2)
            if end == -1:
                out.append(c)
                i += 1
                continue
            block = src[i : end + 2]
            if KEEP_DIRECTIVE.search(block):
                out.append(block)
            else:
                out.append("\n" * block.count("\n"))
            i = end + 2
            continue
        if c in "\"'":
            state = "str"
            quote = c
            out.append(c)
            i += 1
            continue
        if c == "`":
            state = "tpl"
            out.append(c)
            i += 1
            continue
        if c == "{":
            brace_depth += 1
            out.append(c)
            i += 1
            continue
        if c == "}":
            if stack and brace_depth == 0:
                stack.pop()
                state = "tpl"
            else:
                brace_depth = max(0, brace_depth - 1)
            out.append(c)
            i += 1
            continue
        out.append(c)
        i += 1

    return _tidy("".join(out))


def _tidy(src: str) -> str:
    lines = [line.rstrip() for line in src.split("\n")]
    out: list[str] = []
    blank = 0
    for line in lines:
        if line == "":
            blank += 1
            if blank > 1:
                continue
        else:
            blank = 0
        out.append(line)
    return "\n".join(out)


def iter_files(paths: list[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for raw in paths:
        p = pathlib.Path(raw)
        if p.is_dir():
            for f in sorted(list(p.rglob("*.ts")) + list(p.rglob("*.tsx"))):
                if SKIP_PARTS & set(f.parts):
                    continue
                files.append(f)
        elif p.suffix in (".ts", ".tsx"):
            files.append(p)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description="删除 TS/TSX 注释（保留 lint 指令）")
    ap.add_argument("paths", nargs="+")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--write", action="store_true")
    args = ap.parse_args()

    files = iter_files(args.paths)
    if not files:
        print("没有找到 .ts/.tsx 文件", file=sys.stderr)
        return 1

    tb = ta = changed = 0
    for p in files:
        src = p.read_text(encoding="utf-8", errors="replace")
        dst = strip_ts(src)
        tb += sum(1 for line in src.splitlines() if line.strip())
        ta += sum(1 for line in dst.splitlines() if line.strip())
        if dst != src:
            changed += 1

    print(f"文件 {len(files)} 个，需改动 {changed} 个")
    print(f"非空行 {tb} -> {ta}（删 {tb - ta}）")
    if args.write:
        for p in files:
            src = p.read_text(encoding="utf-8", errors="replace")
            dst = strip_ts(src)
            if dst != src:
                p.write_text(dst, encoding="utf-8")
        print(f"已写入 {changed} 个文件")
    else:
        print("干跑，未写入")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

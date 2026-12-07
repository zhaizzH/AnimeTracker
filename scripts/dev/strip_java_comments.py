#!/usr/bin/env python3
"""删除 Java 源文件中的注释，保留字符串字面量与文本块原样。

用法：
    python scripts/dev/strip_java_comments.py <path>... --dry-run
    python scripts/dev/strip_java_comments.py <path>... --write

为什么不用正则：本仓库实测过，朴素 `/\*.*?\*/` 会把 `"/api/client/auth/**"`
这类字符串里的 /** 当作注释起点，一路吃到下一个 */，吞掉真代码
（SecurityConfig.java 被误删 45 行）。所以必须逐字符扫描并跟踪字符串状态。

删除策略：注释替换为等量换行，保持行号不变，便于 diff 与逐处核对。
"""

from __future__ import annotations

import argparse
import pathlib
import sys


def _tidy(src: str) -> str:
    """删除注释后清理残留：行尾空白、注释留下的只装空白的行、连续空行。

    注释被替为等量换行便于定位，但写盘时这些空行应当消失，
    否则每个字段上方会留一行四空格。
    """
    lines = [line.rstrip() for line in src.split("\n")]
    out: list[str] = []
    blank_run = 0
    for line in lines:
        if line == "":
            blank_run += 1
            if blank_run > 1:
                continue
        else:
            blank_run = 0
        out.append(line)
    return "\n".join(out)


def strip_java(src: str) -> str:
    out: list[str] = []
    i = 0
    n = len(src)
    in_str = False
    esc = False
    while i < n:
        c = src[i]
        if in_str:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
            continue
        # Java 文本块（"""…"""）必须先于单引号状态处理：内部不��按 \ 转义，
        # 且允许裸换行。顺序写反的话 """ 会被当成空字符串三次进出。
        if src.startswith('"""', i):
            end = src.find('"""', i + 3)
            if end == -1:
                out.append(c)
                i += 1
                continue
            out.append(src[i:end + 3])
            i = end + 3
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            if j == -1:
                out.append(c)
                i += 1
                continue
            out.append("\n" * src.count("\n", i, j + 2))
            i = j + 2
            continue
        if src.startswith("//", i):
            j = src.find("\n", i)
            if j == -1:
                break
            i = j
            continue
        out.append(c)
        i += 1
    return _tidy("".join(out))


def _code_counts(src: str) -> tuple[int, int, int, int, int, int]:
    """先抹掉字符串与注释内容，再数括号。

    直接数原文字符没有意义：Javadoc 的 `{@code …}` 内联标签自带花括号，
    字符串字面量也常包含括号（如 `startsWith("[")`）。两者都不是代码结构。
    """
    return (
        strip_java(src).count("{"),
        strip_java(src).count("}"),
        strip_java(src).count("("),
        strip_java(src).count(")"),
        strip_java(src).count("["),
        strip_java(src).count("]"),
    )


def balance_preserved(before: str, after: str) -> bool:
    """真正的判据是「删后能编译」，由 mvn 负责。

    这里只做一道便宜的粗检：删后的括号必须自身配平。
    """
    c = _code_counts(after)
    return c[0] == c[1] and c[2] == c[3]


SKIP_PARTS = {"target", "node_modules", ".git", "build"}


def iter_files(paths: list[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for raw in paths:
        p = pathlib.Path(raw)
        if p.is_dir():
            for f in sorted(p.rglob("*.java")):
                if SKIP_PARTS & set(f.parts):
                    continue
                files.append(f)
        elif p.suffix == ".java":
            files.append(p)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description="删除 Java 注释（字符串感知）")
    ap.add_argument("paths", nargs="+")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--write", action="store_true")
    args = ap.parse_args()

    files = iter_files(args.paths)
    if not files:
        print("没有找到 .java 文件", file=sys.stderr)
        return 1

    total_before = total_after = 0
    changed = 0
    broken: list[tuple[pathlib.Path, str]] = []

    for p in files:
        src = p.read_text(encoding="utf-8", errors="replace")
        dst = strip_java(src)
        nb = sum(1 for line in src.splitlines() if line.strip())
        na = sum(1 for line in dst.splitlines() if line.strip())
        total_before += nb
        total_after += na
        if dst != src:
            changed += 1
        if not balance_preserved(src, dst):
            broken.append((p, "删后括号不配平"))

    print(f"文件 {len(files)} 个，需改动 {changed} 个")
    print(f"非空行 {total_before} -> {total_after}（删 {total_before - total_after}）")
    if broken:
        print(f"括号失衡 {len(broken)} 个：", file=sys.stderr)
        for p, why in broken[:10]:
            print(f"  {p} {why}", file=sys.stderr)
        return 1

    if args.write:
        for p in files:
            src = p.read_text(encoding="utf-8", errors="replace")
            dst = strip_java(src)
            if dst != src:
                p.write_text(dst, encoding="utf-8")
        print(f"已写入 {changed} 个文件")
    else:
        print("干跑，未写入")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

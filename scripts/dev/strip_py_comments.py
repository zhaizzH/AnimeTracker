#!/usr/bin/env python3
"""删除 Python 文件中的 docstring 与行注释，保留运行时必需的指令。

用法：
    python scripts/dev/strip_py_comments.py <path>... --dry-run
    python scripts/dev/strip_py_comments.py <path>... --write

保留清单（删了会改变行为或让工具报错）：
- 被 `@tool` 装饰的函数的 docstring —— LangChain 把它当工具描述发给模型，
  缺失时 `from_function` 抛 ValueError。实测 18 个工具依赖它。
- 被 `argparse(description=__doc__)` 引用的模块 docstring —— 删了 --help 变空。
- `# noqa` 与其他 lint 指令 —— 它们是 ruff 的输入。
- `# type: ignore` —— 类型检查指令。

docstring 用 ast 定位（它是语句，删除后不留语法空白）；行注释用 tokenize
定位（能正确跳过字符串里的 `#`）。
"""

from __future__ import annotations

import argparse
import ast
import io
import pathlib
import re
import sys
import tokenize

KEEP_DIRECTIVE = re.compile(r"#\s*(noqa|type:|pragma:|fmt:|isort:)")
# ast.unparse 对裸装饰器名返回 'tool'（无 @ 前缀），对调用式返回
# "tool_call_status(display_name=...)"。两者都要识别。
TOOL_DECORATOR = re.compile(r"^tool$|^tool_call_status\b|\btool\b|\btool_call_status\b")


def _tool_names(tree: ast.AST) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for dec in node.decorator_list:
            src = ast.unparse(dec) if hasattr(ast, "unparse") else ""
            if TOOL_DECORATOR.search(src):
                names.add(node.name)
                break
    return names


def _module_doc_kept(tree: ast.Module, src: str) -> bool:
    if "description=__doc__" not in src and "description = __doc__" not in src:
        return False
    return ast.get_docstring(tree) is not None


def strip_py(src: str) -> str:
    tree = ast.parse(src)
    keep_modules = _module_doc_kept(tree, src)
    keep_funcs = _tool_names(tree)

    # 行范围：要删除的 docstring 语句覆盖的行（1-based，含首尾）
    drop_lines: set[int] = set()
    # 删后 becoming empty 的主体：需要在原 docstring 位置插入 pass
    need_pass: dict[int, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            body = getattr(node, "body", [])
            if not body:
                continue
            first = body[0]
            if not (
                isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)
            ):
                continue
            if isinstance(node, ast.Module) and keep_modules:
                continue
            if (
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name in keep_funcs
            ):
                continue
            # 只有 docstring 一个语句时，删了就成空块，必须补 pass
            if len(body) == 1 and not isinstance(node, ast.Module):
                indent = " " * first.col_offset
                need_pass[first.lineno] = indent + "pass"
            for ln in range(first.lineno, (first.end_lineno or first.lineno) + 1):
                drop_lines.add(ln)

    # 行注释范围：tokenize 能正确跳过字符串
    comment_lines: set[int] = set()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.COMMENT:
                if KEEP_DIRECTIVE.search(tok.string):
                    continue
                comment_lines.add(tok.start[0])
    except tokenize.TokenError:
        pass

    out: list[str] = []
    lines = src.split("\n")
    for lineno, line in enumerate(lines, 1):
        if lineno in need_pass:
            out.append(need_pass[lineno])
            continue
        if lineno in drop_lines:
            continue
        if lineno in comment_lines:
            stripped = line.lstrip()
            if stripped.startswith("#"):
                # 整行注释：删除整行
                continue
            # 行尾注释：只切掉注释部分
            idx = line.find("#")
            if idx > 0:
                out.append(line[:idx].rstrip())
                continue
        out.append(line.rstrip())

    return _tidy("\n".join(out))


def _tidy(src: str) -> str:
    lines = src.split("\n")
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


SKIP_PARTS = {".venv", "node_modules", "__pycache__", ".git", "dist", "build"}


def iter_files(paths: list[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for raw in paths:
        p = pathlib.Path(raw)
        if p.is_dir():
            for f in sorted(p.rglob("*.py")):
                if SKIP_PARTS & set(f.parts):
                    continue
                files.append(f)
        elif p.suffix == ".py":
            files.append(p)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description="删除 Python 注释（保留指令与工具 docstring）")
    ap.add_argument("paths", nargs="+")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--write", action="store_true")
    args = ap.parse_args()

    files = iter_files(args.paths)
    if not files:
        print("没有找到 .py 文件", file=sys.stderr)
        return 1

    tb = ta = changed = 0
    broken: list[tuple[pathlib.Path, str]] = []
    for p in files:
        src = p.read_text(encoding="utf-8", errors="replace")
        try:
            dst = strip_py(src)
        except SyntaxError as exc:
            broken.append((p, f"语法错误 {exc}"))
            continue
        tb += sum(1 for line in src.splitlines() if line.strip())
        ta += sum(1 for line in dst.splitlines() if line.strip())
        if dst != src:
            changed += 1
        # 删除后必须仍可解析：这是最便宜的正确性判据
        try:
            ast.parse(dst)
        except SyntaxError as exc:
            broken.append((p, f"删后不可解析 {exc}"))

    print(f"文件 {len(files)} 个，需改动 {changed} 个")
    print(f"非空行 {tb} -> {ta}（删 {tb - ta}）")
    if broken:
        print(f"失败 {len(broken)} 个：", file=sys.stderr)
        for p, why in broken[:10]:
            print(f"  {p} {why}", file=sys.stderr)
        return 1

    if args.write:
        for p in files:
            src = p.read_text(encoding="utf-8", errors="replace")
            dst = strip_py(src)
            if dst != src:
                p.write_text(dst, encoding="utf-8")
        print(f"已写入 {changed} 个文件")
    else:
        print("干跑，未写入")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

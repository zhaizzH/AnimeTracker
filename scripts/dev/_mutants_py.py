"""输出 Python 源文件的 AST 级变异候选（JSON 到 stdout）。

只改真正影响行为的节点：比较运算、布尔运算、布尔常量、not、算术。
（装饰器、类型注解、导入不在此列，避免产出等价或无法运行的变异。）

每个候选带 UTF-8 字节偏移，主脚本按字节切片应用与还原。
"""

from __future__ import annotations

import ast
import json
import sys


COMPARE_MAP = {
    ast.Lt: ast.GtE,
    ast.LtE: ast.Gt,
    ast.Gt: ast.LtE,
    ast.GtE: ast.Lt,
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
    ast.In: ast.NotIn,
    ast.NotIn: ast.In,
}

BINOP_MAP = {
    ast.Add: ast.Sub,
    ast.Sub: ast.Add,
}

BOOLOP_MAP = {
    ast.And: ast.Or,
    ast.Or: ast.And,
}


def source_of(node: ast.AST, src: str, offset_map) -> tuple[int, int]:
    return node.lineno, node.col_offset


def main(path: str) -> int:
    with open(path, "rb") as handle:
        raw = handle.read()
    src = raw.decode("utf-8")
    tree = ast.parse(src)

    text = src
    # 为 (行, 列) 构建 UTF-8 字节偏移：ast 的 col_offset 是 UTF-8 字节偏移，
    # 与 Python 3.8+ 行为一致，直接用即可。
    line_starts = [0]
    for line in text.splitlines(keepends=True):
        line_starts.append(line_starts[-1] + len(line))

    def byte_pos(line: int, col: int) -> int:
        return len(text[: line_starts[line - 1] + col].encode("utf-8"))

    out = []

    def cmp_op_symbol(node: ast.cmpop) -> str:
        return {
            ast.Eq: "==",
            ast.NotEq: "!=",
            ast.Lt: "<",
            ast.LtE: "<=",
            ast.Gt: ">",
            ast.GtE: ">=",
            ast.In: "in",
            ast.NotIn: "not in",
        }[type(node)]

    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            op = node.ops[0]
            if type(op) in COMPARE_MAP:
                target = COMPARE_MAP[type(op)]
                # 用目标操作符文本定位：在该比较的区间里找运算符原文
                start = byte_pos(node.left.end_lineno, node.left.end_col_offset)
                end = byte_pos(node.comparators[0].lineno, node.comparators[0].col_offset)
                segment = src.encode("utf-8")[start:end].decode("utf-8")
                symbol = cmp_op_symbol(op)
                target_symbol = {
                    ast.GtE: ">=",
                    ast.Gt: ">",
                    ast.LtE: "<=",
                    ast.Lt: "<",
                    ast.NotEq: "!=",
                    ast.Eq: "==",
                    ast.NotIn: "not in",
                    ast.In: "in",
                }[target]
                idx = seg_index_segment(segment, symbol)
                if idx is None:
                    continue
                s = start + idx
                e = s + len(symbol.encode("utf-8"))
                out.append(
                    {
                        "op": f"cmp:{symbol}->{target_symbol}",
                        "startByte": s,
                        "endByte": e,
                        "replacement": target_symbol,
                        "line": node.lineno,
                        "text": symbol,
                    }
                )
        elif isinstance(node, ast.BinOp) and type(node.op) in BINOP_MAP:
            symbol = "+" if isinstance(node.op, ast.Add) else "-"
            target_symbol = "-" if symbol == "+" else "+"
            start = byte_pos(node.left.end_lineno, node.left.end_col_offset)
            end = byte_pos(node.right.lineno, node.right.col_offset)
            segment = src.encode("utf-8")[start:end].decode("utf-8")
            idx = seg_index_segment(segment, symbol)
            if idx is None:
                continue
            s = start + idx
            e = s + len(symbol)
            out.append(
                {
                    "op": f"bin:{symbol}->{target_symbol}",
                    "startByte": s,
                    "endByte": e,
                    "replacement": target_symbol,
                    "line": node.lineno,
                    "text": symbol,
                }
            )
        elif isinstance(node, ast.BoolOp) and type(node.op) in BOOLOP_MAP:
            symbol = "and" if isinstance(node.op, ast.And) else "or"
            target_symbol = "or" if symbol == "and" else "and"
            start = byte_pos(node.values[0].end_lineno, node.values[0].end_col_offset)
            end = byte_pos(node.values[1].lineno, node.values[1].col_offset)
            segment = src.encode("utf-8")[start:end].decode("utf-8")
            idx = seg_index_segment(segment, symbol)
            if idx is None:
                continue
            s = start + idx
            e = s + len(symbol)
            out.append(
                {
                    "op": f"bool:{symbol}->{target_symbol}",
                    "startByte": s,
                    "endByte": e,
                    "replacement": target_symbol,
                    "line": node.lineno,
                    "text": symbol,
                }
            )
        elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
            symbol = "True" if node.value else "False"
            target_symbol = "False" if node.value else "True"
            s = byte_pos(node.lineno, node.col_offset)
            e = s + len(symbol)
            out.append(
                {
                    "op": f"const:{symbol}->{target_symbol}",
                    "startByte": s,
                    "endByte": e,
                    "replacement": target_symbol,
                    "line": node.lineno,
                    "text": symbol,
                }
            )
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            s = byte_pos(node.lineno, node.col_offset)
            # ``not in`` 的 Not 节点 col_offset 落在 ``not`` 上，但源码里 ``not``/``in``
            # 之间只有一个空格；无条件跳过 3 字节会把 ``in`` 一起删掉，改成永不成立的
            # ``x  y`` 语法错误。只删 ``not `` 四个字节（含空格）。
            out.append(
                {
                    "op": "not:remove",
                    "startByte": s,
                    "endByte": s + 4,
                    "replacement": "",
                    "line": node.lineno,
                    "text": "not ",
                }
            )

    json.dump(out, sys.stdout, ensure_ascii=False)
    return 0


def seg_index_segment(segment: str, symbol: str):
    """在运算符两侧的源代码片段里定位运算符原文。"""
    idx = segment.find(symbol)
    if idx < 0:
        return None
    return len(segment[:idx].encode("utf-8"))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))

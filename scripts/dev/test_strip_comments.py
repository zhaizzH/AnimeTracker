"""三个注释删除脚本的回归测试。

用法：
    cd scripts/dev && python -m pytest test_strip_comments.py -v
    （也可从仓库根：python -m pytest scripts/dev/test_strip_comments.py）

每条用例都是本会话实际踩过的坑，不是凭空设想的边界：
- Java 文本块（三个双引号）的判定顺序写反，`MinioConfig.java` 的文本块会被当空字符串处理
- Python `ast.unparse` 对裸装饰器返回 'tool'（无 @ 前缀），导致 18 个工具的 docstring 全删
- 删完 docstring 后主体变空，缺 pass 就是 SyntaxError
- 朴素正则删除会从字符串里的 /api/** 开始吃，吞掉真代码
- .venv 未排除，dry-run 曾扫到 6,139 个第三方文件
"""

from __future__ import annotations

import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))

from strip_java_comments import strip_java  # noqa: E402
from strip_py_comments import strip_py  # noqa: E402
from strip_ts_comments import strip_ts  # noqa: E402


class TestJava:
    def test_block_comment_removed(self):
        assert strip_java("class A {\n    /** doc */\n    int x;\n}") == "class A {\n\n    int x;\n}"

    def test_line_comment_removed(self):
        assert strip_java("int x; // note") == "int x;"

    def test_string_with_block_marker_kept(self):
        # SecurityConfig.java 有 "/api/client/auth/**"，朴素正则会从这里开始吃
        src = 'String p = "/api/client/auth/**";'
        assert strip_java(src) == src

    def test_string_with_close_marker_kept(self):
        src = 'String p = "x*/y";'
        assert strip_java(src) == src

    def test_string_with_line_marker_kept(self):
        src = 'String p = "a//b";'
        assert strip_java(src) == src

    def test_text_block_kept(self):
        # MinioConfig.java 用文本块写 JSON policy，里面有 /* 和 //
        src = 'String s = """\n/** not a comment */\n{"a": "b//c"}\n""";'
        assert strip_java(src) == src

    def test_text_block_removal_does_not_eat_code_after(self):
        src = 'String s = """\nx\n""";\nint y; // gone'
        assert strip_java(src) == 'String s = """\nx\n""";\nint y;'

    def test_escaped_quote_in_string(self):
        src = 'String s = "he said \\"/* x */\\"";'
        assert strip_java(src) == src

    def test_only_docstring_body_becomes_empty(self):
        # 类里只有 Javadoc 时删完只剩空花括号，这是合法 Java
        assert strip_java("class A {\n    /** doc */\n}") == "class A {\n\n}"


class TestPython:
    def test_function_docstring_removed(self):
        src = 'def f():\n    """doc"""\n    return 1\n'
        assert "doc" not in strip_py(src)

    def test_tool_docstring_kept(self):
        # 实测删了抛 ValueError: Function must have a docstring
        src = (
            "@tool\n"
            "def get_x(a: int) -> dict:\n"
            '    """获取 X。a: 参数"""\n'
            "    return {}\n"
        )
        assert "获取 X" in strip_py(src)

    def test_tool_call_status_docstring_kept(self):
        src = (
            "@tool\n"
            '@tool_call_status(display_name="X", retryable_read=True)\n'
            "def get_y() -> dict:\n"
            '    """获取 Y"""\n'
            "    return {}\n"
        )
        assert "获取 Y" in strip_py(src)

    def test_plain_function_docstring_not_confused_with_tool(self):
        # 名字像工具但不是 @tool 装饰的，应当删
        src = 'def tool():\n    """doc"""\n    return 1\n'
        assert "doc" not in strip_py(src)

    def test_body_only_docstring_gets_pass(self):
        # 删了 docstring 后函数体为空 -> 必须补 pass，否则 SyntaxError
        src = 'def f():\n    """doc"""\n'
        out = strip_py(src)
        compile(out, "<test>", "exec")
        assert "pass" in out

    def test_class_with_only_docstring_gets_pass(self):
        src = 'class C:\n    """doc"""\n'
        out = strip_py(src)
        compile(out, "<test>", "exec")
        assert "pass" in out

    def test_noqa_kept(self):
        src = "def f(a):  # noqa: ANN001\n    return a\n"
        assert "noqa" in strip_py(src)

    def test_type_ignore_kept(self):
        src = "x = 1  # type: ignore[assignment]\n"
        assert "type: ignore" in strip_py(src)

    def test_comment_inside_string_kept(self):
        src = 'x = "# not a comment"\n'
        assert "# not a comment" in strip_py(src)

    def test_argparse_docstring_kept(self):
        src = (
            '"""模块说明"""\n'
            "import argparse\n"
            "p = argparse.ArgumentParser(description=__doc__)\n"
        )
        assert "模块说明" in strip_py(src)

    def test_module_docstring_removed_when_not_used(self):
        src = '"""模块说明"""\n\nx = 1\n'
        assert "模块说明" not in strip_py(src)


class TestTypeScript:
    def test_line_comment_removed(self):
        assert strip_ts("const a = 1; // note") == "const a = 1;"

    def test_block_comment_removed(self):
        assert strip_ts("/* doc */\nconst b = 1;") == "\nconst b = 1;"

    def test_url_in_string_kept(self):
        src = 'const u = "http://x//y";'
        assert strip_ts(src) == src

    def test_template_literal_comment_markers_kept(self):
        src = "const t = `a // not comment`;"
        assert strip_ts(src) == src

    def test_nested_expression_in_template(self):
        src = "const t = `${x /* c */}`;"
        assert "/* c */" not in strip_ts(src)

    def test_eslint_disable_next_line_kept(self):
        src = "// eslint-disable-next-line foo\nconst c = 1;"
        assert "eslint-disable-next-line" in strip_ts(src)

    def test_eslint_disable_block_kept(self):
        src = "/* eslint-disable jsx-a11y/x -- 理由 */\nconst d = 1;"
        assert "eslint-disable" in strip_ts(src)

    def test_ts_expect_error_kept(self):
        src = "// @ts-expect-error 上游类型缺失\nconst e = 1;"
        assert "@ts-expect-error" in strip_ts(src)

    def test_reference_directive_kept(self):
        src = '/// <reference types="vite/client" />'
        assert "reference" in strip_ts(src)


class TestFileSelection:
    def test_java_skips_target(self, tmp_path: pathlib.Path):
        from strip_java_comments import iter_files

        (tmp_path / "target").mkdir()
        (tmp_path / "target" / "Gen.java").write_text("class Gen {}", encoding="utf-8")
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "Real.java").write_text("class Real {}", encoding="utf-8")
        found = iter_files([str(tmp_path)])
        names = {f.name for f in found}
        assert names == {"Real.java"}, f"target/ 应被跳过，实际 {names}"

    def test_python_skips_venv(self, tmp_path: pathlib.Path):
        from strip_py_comments import iter_files

        (tmp_path / ".venv" / "lib").mkdir(parents=True)
        (tmp_path / ".venv" / "lib" / "site.py").write_text("x = 1\n", encoding="utf-8")
        (tmp_path / "app").mkdir()
        (tmp_path / "app" / "real.py").write_text("y = 2\n", encoding="utf-8")
        names = {f.name for f in iter_files([str(tmp_path)])}
        assert names == {"real.py"}, f".venv/ 应被跳过，实际 {names}"

    def test_ts_skips_node_modules(self, tmp_path: pathlib.Path):
        from strip_ts_comments import iter_files

        (tmp_path / "node_modules" / "pkg").mkdir(parents=True)
        (tmp_path / "node_modules" / "pkg" / "i.ts").write_text("x", encoding="utf-8")
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "real.ts").write_text("y", encoding="utf-8")
        names = {f.name for f in iter_files([str(tmp_path)])}
        assert names == {"real.ts"}, f"node_modules/ 应被跳过，实际 {names}"


class TestBrokenInput:
    def test_python_syntax_error_raises(self):
        with pytest.raises(SyntaxError):
            strip_py("def f(:\n")

    def test_java_unterminated_block_comment_kept(self):
        # 未闭合的 /* 不应导致崩溃：原样保留，交给编译器报错
        src = "class A { /* unterminated"
        assert strip_java(src) == src

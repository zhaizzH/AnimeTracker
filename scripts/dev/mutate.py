"""一次性变异验证：改几行 → 跑指定测试 → 无论结果如何都还原。

为什么要有这个脚本：手写还原只有两种写法，两种都会出事。

- ``git checkout HEAD -- <path>`` 会把**未暂存**的改动一起丢掉（2026-11 实际发生：
  整片迁移被还原，重做 20 分钟）。
- 手抄一份 ``cp`` 也有方向错的风险（备份覆盖当前、或忘了还原）。

脚本把「改哪里、断言原文唯一存在、跑什么、还原」收进一次调用，还原在 ``finally`` 里。

用法::

    python scripts/dev/mutate.py \
        --file backend/agent/app/adapters/business_envelope.py \
        --old "BusinessOutcome.UNKNOWN" --new "BusinessOutcome.REJECTED" \
        --cwd backend/agent -- python -m pytest tests/adapters -q

退出码：0 = 变异被测试杀死（预期）；1 = 变异存活或发生错误（需要处理）。
每条变异都会被还原，``git status`` 在运行前后应保持不变。
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="一次性变异验证，结束后自动还原")
    parser.add_argument("--file", required=True, type=Path, help="被变异的文件")
    parser.add_argument("--old", required=True, help="原文（必须在文件里恰好出现一次）")
    parser.add_argument("--new", required=True, help="替换成的文本")
    parser.add_argument("--cwd", default=".", help="运行命令的工作目录")
    parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="-- 之后是要跑的测试命令",
    )
    args = parser.parse_args(argv)
    if args.command and args.command[0] == "--":
        args.command = args.command[1:]
    if not args.command:
        parser.error("缺少测试命令：用 -- <command...> 传入")
    return args


def main(argv: list[str]) -> int:
    args = _parse_args(argv)
    target: Path = args.file
    original = target.read_text(encoding="utf-8")

    occurrences = original.count(args.old)
    if occurrences != 1:
        print(
            f"[mutate] 原文在 {target} 里出现 {occurrences} 次（要求恰好 1 次），拒绝变异",
            file=sys.stderr,
        )
        return 1

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".bak", delete=False) as backup:
        backup.write(original)
        backup_path = Path(backup.name)

    try:
        target.write_text(original.replace(args.old, args.new, 1), encoding="utf-8")
        print(f"[mutate] 已变异 {target}：{args.old!r} → {args.new!r}", flush=True)
        result = subprocess.run(args.command, cwd=args.cwd)
    finally:
        # 还原优先于一切：即使命令被 Ctrl-C 打断，也不能把变异留在工作区。
        shutil.copyfile(backup_path, target)
        backup_path.unlink(missing_ok=True)

    restored = target.read_text(encoding="utf-8") == original
    print(f"[mutate] 已还原 {target}（一致={restored}）", flush=True)
    if not restored:
        print("[mutate] 还原后内容不一致，检查工作区！", file=sys.stderr)
        return 1
    if result.returncode != 0:
        print("[mutate] KILLED：有用例转红，变异被守住", flush=True)
        return 0
    print("[mutate] SURVIVED：全部用例仍绿，这条变异没有测试能杀", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

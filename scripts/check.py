"""リポジトリの検査を回す。検査の定義はここだけに置き、CI も手元もこれを使う。

使い方: uv run --locked scripts/check.py [id ...]（id を省くと全部）

どれかが落ちても最後まで回し、落ちた検査の出力を出して終了コード 1 で終わる。
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = {
    "rumdl": ["rumdl", "check", "."],
    "shuck-check": ["shuck", "check", "."],
    "shuck-format": ["shuck", "format", "--check", "."],
    # --markdown が無いと Markdown の frontmatter を見ない。ryl format は構文エラーを飛ばして 0 で終わる。
    "ryl-check": ["ryl", "check", "--markdown", "."],
    "ryl-format": ["ryl", "format", "--check", "--markdown", "."],
    # shellcheck と pyflakes は、入っている端末でだけ指摘が増えるので使わない。
    "arbitre": ["arbitre", "--shellcheck=", "--pyflakes="],
    "check-plugins": [sys.executable, "scripts/check-plugins.py"],
    "pytest": ["pytest", "-q", "scripts"],
    "claude-plugin-validate": [sys.executable, "scripts/validate-plugins.py"],
}


def run(command: list[str]) -> tuple[bool, bytes]:
    try:
        result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as e:
        return False, f"{command[0]} を起動できない: {e}\n".encode()
    return result.returncode == 0, result.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description="リポジトリの検査を回す")
    parser.add_argument("ids", nargs="*", metavar="id", help=f"回す検査: {', '.join(CHECKS)}")
    ids = parser.parse_args().ids or list(CHECKS)
    if unknown := [i for i in ids if i not in CHECKS]:
        parser.error(f"知らない検査: {', '.join(unknown)}（{', '.join(CHECKS)} のどれか）")
    failed = False
    for check_id in ids:
        ok, output = run(CHECKS[check_id])
        print(f"{'OK' if ok else 'NG'}  {check_id}", flush=True)
        if not ok:
            failed = True
            sys.stdout.buffer.write(output)
            sys.stdout.flush()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

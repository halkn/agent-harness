"""検査をまとめて回す。途中で落ちても残りを続け、最後に落ちたものを挙げて終了コード 1 で終わる。

`uv run scripts/verify.py` で呼ぶ。道具は pyproject.toml の dev group と uv.lock の版を使う。
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = [
    ["rumdl", "check", "."],
    # --markdown が無いと Markdown の frontmatter を見ない。ryl format は構文エラーを飛ばして 0 で終わるので、check も要る。
    ["ryl", "check", "--markdown", "."],
    ["ryl", "format", "--check", "--markdown", "."],
    ["shuck", "check", "."],
    ["shuck", "format", "--diff", "."],
    ["ruff", "check", "."],
    ["ruff", "format", "--diff", "."],
    ["ty", "check", "scripts"],
    # plugin のスクリプトは利用者の環境の python3 で動く。版は pyproject.toml の per-file-target-version と揃える。
    ["ty", "check", "--python-version", "3.9", "plugins", "plugins/craft/evals/bin/gh"],
    ["python", "scripts/check-plugins.py"],
    ["pytest", "--quiet"],
]


def main() -> int:
    failed = []
    for command in CHECKS:
        print(f"$ {' '.join(command)}", flush=True)
        if subprocess.run(command, cwd=ROOT, check=False).returncode != 0:
            failed.append(" ".join(command))
    for command in failed:
        print(f"NG: {command}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

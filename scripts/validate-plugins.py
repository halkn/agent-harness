"""マーケットプレイスと各 plugin を claude plugin validate --strict で検証する。

マーケットプレイスの検証は skill を見ないので、plugin ごとにも回す。
claude の版は固定せず、PATH にあるものを使う。
"""

import os
import subprocess
import sys
from pathlib import Path

# plugin.json の無いディレクトリでは、この 3 つがどれも無いと manifest が無いとしてエラーになる。
VALIDATED = ["skills", "agents", "commands"]


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    plugins = [d for d in sorted((root / "plugins").iterdir()) if any((d / name).is_dir() for name in VALIDATED)]
    env = {**os.environ, "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
    failed = False
    for target in [root, *plugins]:
        try:
            result = subprocess.run(["claude", "plugin", "validate", "--strict", target], env=env)
        except FileNotFoundError:
            print("claude が PATH に無い。Claude Code を入れる", file=sys.stderr)
            return 1
        failed = failed or result.returncode != 0
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

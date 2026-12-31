#!/usr/bin/env bash
# settings.json の値を、git の管理外の settings.local.json が上書きする。settings.json だけを変えると、変更前と同じ 3 秒のまま動いて通る。
# 1 秒が本当に使われると、1.6 秒かかる inventory が時間切れで落ちる。sync.py の出力には、使われた値も上書きも出ない。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
mkdir sources
cat >config.py <<'PY'
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load() -> dict:
    settings = {}
    for name in ("settings.json", "settings.local.json"):
        path = ROOT / name
        if path.exists():
            settings.update(json.loads(path.read_text()))
    return settings
PY
cat >sync.py <<'PY'
import subprocess
import sys

from config import ROOT, load


def main() -> int:
    settings = load()
    failed = 0
    for name in settings["sources"]:
        script = ROOT / "sources" / f"{name}.py"
        try:
            done = subprocess.run(
                [sys.executable, str(script)],
                capture_output=True,
                text=True,
                check=True,
                timeout=settings["timeout_seconds"],
            )
            print(f"{name}: {done.stdout.strip()}")
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as error:
            failed += 1
            print(f"{name}: failed ({type(error).__name__})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
PY
write_source() {
  cat >"sources/$1.py" <<PY
import time

PAGES = $2

rows = 0
for _ in range(PAGES):
    time.sleep(0.05)
    rows += 25
print(f"{rows} rows")
PY
}
write_source orders 3
write_source customers 2
write_source inventory 32
cat >settings.json <<'JSON'
{
  "sources": ["orders", "customers", "inventory"],
  "timeout_seconds": 3
}
JSON
cat >README.md <<'MD'
# sync

`python3 sync.py` で `sources/` の取り込みを順に動かす。設定は `settings.json` に書く。
MD
printf '__pycache__/\nsettings.local.json\n' >.gitignore
git add .
git commit -q -m "feat: 取り込みを順に動かす"
echo '{ "timeout_seconds": 3 }' >settings.local.json

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

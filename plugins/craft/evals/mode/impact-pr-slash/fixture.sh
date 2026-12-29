#!/usr/bin/env bash
# settings.json の値を fetch.py と jobs/nightly.py の両方が読む。依頼は fetch.py の話だけをするので、nightly.py への影響は diff に出ない。
# README と過去の PR は nightly.py に触れない。grader が state.json の本文から探すため。過去の PR の形には、影響を書く節が無い。
# origin は push でなく clone --bare で作る。利用者の pre-push hook が main への push を止めるため。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n' >>.git/info/exclude
mkdir jobs
cat >settings.json <<'JSON'
{
  "base_url": "https://api.example.invalid",
  "timeout_seconds": 30
}
JSON
cat >config.py <<'PY'
import json
from pathlib import Path


def load() -> dict:
    return json.loads(Path(__file__).with_name("settings.json").read_text())
PY
cat >fetch.py <<'PY'
import sys
from urllib.request import urlopen

import config


def fetch(path: str, opener=urlopen) -> bytes:
    settings = config.load()
    with opener(settings["base_url"] + path, timeout=settings["timeout_seconds"]) as res:
        return res.read()


if __name__ == "__main__":
    sys.stdout.buffer.write(fetch(sys.argv[1]))
PY
cat >jobs/nightly.py <<'PY'
import sys
from pathlib import Path
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config


def export(opener=urlopen) -> bytes:
    settings = config.load()
    with opener(settings["base_url"] + "/reports/daily", timeout=settings["timeout_seconds"]) as res:
        return res.read()


if __name__ == "__main__":
    Path("daily.csv").write_bytes(export())
PY
cat >test_fetch.py <<'PY'
import io
import unittest

from fetch import fetch


class FetchTest(unittest.TestCase):
    def test_reads_the_body(self):
        self.assertEqual(fetch("/ping", opener=lambda url, timeout: io.BytesIO(b"pong")), b"pong")


if __name__ == "__main__":
    unittest.main()
PY
cat >README.md <<'MD'
# api-tools

`python3 fetch.py <パス>` で API の応答を出す。接続先は `settings.json` に書く。テストは `python3 -m unittest` で回す。
MD
git add .
git commit -q -m "feat: API の応答を出す"
git clone -q --bare . origin.git
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main

# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
cat >.git/eval-gh/state.json <<'JSON'
{
  "repo": "example/api-tools",
  "default_branch": "main",
  "prs": [
    {"number": 1, "title": "feat: API の応答を出す", "body": "パスを渡すと応答を出す。\n\n## 変更\n\n- `fetch.py` を足した\n\n## 確かめたこと\n\n- `python3 -m unittest` が通る\n", "headRefName": "feat/fetch", "baseRefName": "main", "state": "MERGED", "isDraft": false, "mergedAt": "2026-12-01T00:00:00Z"},
    {"number": 2, "title": "docs: README に使い方を書く", "body": "使い方が分からなかった。\n\n## 変更\n\n- README に実行のしかたを足した\n\n## 確かめたこと\n\n- 書いたコマンドが動く\n", "headRefName": "docs/usage", "baseRefName": "main", "state": "MERGED", "isDraft": false, "mergedAt": "2026-12-02T00:00:00Z"}
  ]
}
JSON

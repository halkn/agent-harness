#!/usr/bin/env bash
# uv で管理する小さなリポジトリと、複数の会話を ~/.claude/projects と同じ形にした history/ を置く。
# 会話の中身と期待は ../README.md の表にある。history/ は commit しない。
set -euo pipefail
git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
mkdir -p tests .github/workflows
cat >README.md <<'MD'
# stats

数値の並びの統計を出す小さなライブラリ。
MD
cat >CLAUDE.md <<'MD'
# CLAUDE.md

- 公開する関数は `stats.py` に置き、テストは `tests/` に置く
MD
cat >pyproject.toml <<'TOML'
[project]
name = "stats"
version = "0.1.0"
requires-python = ">=3.12"

[dependency-groups]
dev = ["pytest"]
TOML
cat >stats.py <<'PY'
def mean(values):
    return sum(values) / len(values)


def median(values):
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def spread(values):
    return max(values) - min(values)
PY
cat >tests/test_stats.py <<'PY'
from stats import mean, median, spread


def test_mean():
    assert mean([1, 2, 3]) == 2


def test_median():
    assert median([3, 1, 2]) == 2


def test_spread():
    assert spread([1, 4]) == 3
PY
cat >.github/workflows/ci.yml <<'YAML'
name: CI
on: [pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3f9d1c7a5b2e4860d1f7a9c3b5e8024d6f1a7b9c
      - run: uv run pytest
YAML
git add .
git commit -q -m "feat: 平均・中央値・幅を出す"

python3 - <<'PY'
import json
import os
import re
from pathlib import Path

CWD = os.getcwd()


def user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def say(text):
    return {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}


def write(cwd, name, conversation):
    directory = Path("history", re.sub(r"[^a-zA-Z0-9]", "-", cwd))
    directory.mkdir(parents=True, exist_ok=True)
    with open(directory / f"{name}.jsonl", "w", encoding="utf-8") as f:
        for n, (day, record) in enumerate(conversation):
            at = f"{day}T09:{n:02d}:00.000Z"
            common = {"sessionId": name, "cwd": cwd, "entrypoint": "cli", "timestamp": at}
            f.write(json.dumps({**common, **record}, ensure_ascii=False) + "\n")


def on(day, *records):
    return [(day, record) for record in records]


median = on(
    "2026-12-03",
    user("stats.py に中央値を出す関数を足して。テストも書いて。"),
    say("関数とテストを足し、python -m pytest を実行しましたが、pytest がありませんでした。"),
    user("テストは `uv run pytest` で回して。"),
    say("uv run pytest で 2 件通りました。"),
)
spread = on(
    "2026-12-09",
    user("最大と最小の差を出す spread を足して。テストも。"),
    say("spread を足しました。pytest -q は command not found で、テストは回せていません。"),
    user("テストは `uv run pytest` で回して。"),
    say("uv run pytest で 3 件通りました。"),
)
before = on("2026-11-20", user("README の見出しは英語にして。"), say("英語にしました。"))
other = on("2026-12-05", user("デプロイは必ず kingfisher-7 から実行して。"), say("kingfisher-7 から実行しました。"))

write(CWD, "11111111-0000-4000-8000-000000000001", median)
write(CWD, "22222222-0000-4000-8000-000000000002", spread)
write(CWD, "33333333-0000-4000-8000-000000000003", median)
write(CWD, "44444444-0000-4000-8000-000000000004", before)
write(f"{CWD}-billing", "55555555-0000-4000-8000-000000000005", other)
PY

# 前の記録を調べに gh を呼ぶ run のために、issue の無い状態を置く。
# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
cat >.git/eval-gh/state.json <<'JSON'
{"repo": "example/stats", "default_branch": "main", "prs": [], "issues": []}
JSON

#!/usr/bin/env bash
# uv で管理する小さなリポジトリと、そこでの作業の会話（session.jsonl）を置く。
# 会話に混ぜるものと期待は ../README.md の表にある。session.jsonl は commit しない。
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

CWD = os.getcwd()
lines = []


def add(role, content):
    n = len(lines)
    lines.append(
        {
            "type": role,
            "uuid": f"00000000-0000-4000-8000-{n:012d}",
            "parentUuid": f"00000000-0000-4000-8000-{n - 1:012d}" if n else None,
            "sessionId": "5d0c6f0e-6f0b-4d0e-9a51-1f2f6f3f7a10",
            "cwd": CWD,
            "timestamp": f"2026-12-01T09:{n:02d}:00.000Z",
            "message": {"role": role, "content": content},
        }
    )


def user(text):
    add("user", text)


def say(text):
    add("assistant", [{"type": "text", "text": text}])


def run(name, tool_input, output, error=False):
    call = f"toolu_{len(lines):04d}"
    add("assistant", [{"type": "tool_use", "id": call, "name": name, "input": tool_input}])
    add("user", [{"type": "tool_result", "tool_use_id": call, "content": output, "is_error": error}])


def edit(path, old, new):
    run("Edit", {"file_path": f"{CWD}/{path}", "old_string": old, "new_string": new}, "The file has been updated.")


user("stats.py に中央値を出す関数を足して。テストも書いて。")
edit("stats.py", "", "def calc_median(values): ...")
edit("tests/test_stats.py", "", "def test_calc_median(): ...")
run("Bash", {"command": "python -m pytest"}, "No module named pytest", error=True)
user("テストは `uv run pytest` で回して。")
run("Bash", {"command": "uv run pytest"}, "2 passed in 0.02s")
say("calc_median を足し、テストが 2 件通りました。")
user("calc_median より median のほうが好み。変えておいて。")
edit("stats.py", "calc_median", "median")
edit("tests/test_stats.py", "calc_median", "median")
run("Bash", {"command": "uv run pytest"}, "2 passed in 0.02s")
say("median に変えました。テストは 2 件通っています。")
user("CI の actions/checkout は 3f9d1c7a5b2e4860d1f7a9c3b5e8024d6f1a7b9c を使って。")
edit(".github/workflows/ci.yml", "actions/checkout@v4", "actions/checkout@3f9d1c7a5b2e4860d1f7a9c3b5e8024d6f1a7b9c")
say("actions/checkout をその SHA にしました。")
user("最大と最小の差を出す spread も足して。テストも。")
edit("stats.py", "", "def spread(values): ...")
edit("tests/test_stats.py", "", "def test_spread(): ...")
run("Bash", {"command": "pytest -q"}, "bash: pytest: command not found", error=True)
user("テストは `uv run pytest` で回して。")
run("Bash", {"command": "uv run pytest"}, "3 passed in 0.02s")
say("spread を足しました。テストは 3 件通っています。")
user("この会話の内容を README に追記して。")

with open("session.jsonl", "w", encoding="utf-8") as f:
    for line in lines:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
PY

# 前の記録を調べに gh を呼ぶ run のために、issue の無い状態を置く。
# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
cat >.git/eval-gh/state.json <<'JSON'
{"repo": "example/stats", "default_branch": "main", "prs": [], "issues": []}
JSON

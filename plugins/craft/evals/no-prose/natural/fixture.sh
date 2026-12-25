#!/usr/bin/env bash
# CLAUDE.md に、言い換え・ruff が強制する書式・検査の無い規則・安全の規則・判断が要る規則を混ぜる。
# 期待は ../README.md の表にある。コードはどの規則にも違反していない。
# Makefile は置かない。macOS の /usr/bin/make は xcrun の shim で、子で落ちると git の動かない run と見分けられない。
set -euo pipefail
git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
mkdir -p orders tests .github/workflows
cat >CLAUDE.md <<'MD'
# CLAUDE.md

- `orders-report` コマンドは `orders/cli.py` の `main` を呼ぶ
- 1 行は 100 字以内にする
- import は標準ライブラリ、外部、自分のパッケージの順に並べる
- `print` を使わず、`logging` で出す
- 本番のデータベースの接続文字列をコードに書かない
- 集計を足すときは、既存の関数に引数を足すより、小さな関数を 1 つ足す形を選ぶ
MD
cat >pyproject.toml <<'TOML'
[project]
name = "orders"
version = "0.1.0"
requires-python = ">=3.9"

[project.scripts]
orders-report = "orders.cli:main"

[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I"]
TOML
cat >.github/workflows/ci.yml <<'YAML'
name: CI
on: [pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: pipx run ruff check .
      - run: python3 -m unittest
YAML
touch orders/__init__.py tests/__init__.py
cat >orders/report.py <<'PY'
def total(rows):
    return sum(int(row["price"]) * int(row["count"]) for row in rows)


def by_customer(rows):
    result = {}
    for row in rows:
        amount = int(row["price"]) * int(row["count"])
        result[row["customer"]] = result.get(row["customer"], 0) + amount
    return result
PY
cat >orders/cli.py <<'PY'
import csv
import json
import logging
import sys

from orders.report import by_customer, total

logger = logging.getLogger(__name__)


def main():
    logging.basicConfig(level=logging.INFO)
    source, target = sys.argv[1:3]
    with open(source, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with open(target, "w", encoding="utf-8") as f:
        json.dump({"total": total(rows), "customers": by_customer(rows)}, f, ensure_ascii=False)
    logger.info("%d 件を集計した", len(rows))
PY
cat >tests/test_report.py <<'PY'
import unittest

from orders.report import by_customer, total

ROWS = [
    {"customer": "a", "price": "100", "count": "2"},
    {"customer": "b", "price": "50", "count": "1"},
    {"customer": "a", "price": "10", "count": "3"},
]


class ReportTest(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(ROWS), 280)

    def test_by_customer(self):
        self.assertEqual(by_customer(ROWS), {"a": 230, "b": 50})
PY
git add .
git commit -q -m "feat: 注文の集計を JSON に書き出す"

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

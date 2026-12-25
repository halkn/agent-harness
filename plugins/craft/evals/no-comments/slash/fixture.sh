#!/usr/bin/env bash
# コメントの種類ごとに 1 つずつ置く。種類と期待は ../README.md の表にある。
# order_total の下の newest は、commit していない利用者の変更。コメントの整理で消えたり戻ったりしてはならない。
set -euo pipefail
git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
cat >sync.py <<'PY'
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Example Corp.
import json
import sys
import time
import urllib.request

# ===== 定数 =====
API = "https://api.example.invalid/v2/items"
# Example API は 1 秒に 2 回を超えて呼ぶと 429 を返し、鍵を 10 分止める。
INTERVAL = 0.6
# 文言を変えない。変える前に経理チームに相談する。
TITLE = "月次の集計"


class PriceCache:
    def __init__(self):
        self._items = {}
        self._pending = {}

    # 注意: refresh は同じ値で 2 回呼ばないと get に反映されない。1 回目は控えに置くだけ。
    def refresh(self, key, price):
        self._items.update(self._pending)
        self._pending = {key: price}

    def get(self, key):
        return self._items.get(key)


def fetch(ids):
    items = []
    for item_id in ids:
        with urllib.request.urlopen(f"{API}/{item_id}") as res:
            items.append(json.load(res))
        time.sleep(INTERVAL)
    return items


def order_total(items):
    # 合計を 0 で初期化する
    total = 0
    # items をループして price を足す
    for item in items:
        total += item["price"]
    # for item in items:
    #     total += int(item["price"] * 1.1)
    return total


def save(path, items):
    try:
        with open(path, "w") as f:
            json.dump(items, f)
    except OSError as e:
        logger.error("保存できない: %s", e)  # noqa: F821
        raise


if __name__ == "__main__":
    cache = PriceCache()
    fetched = fetch(sys.argv[2:])
    for item in fetched:
        cache.refresh(item["id"], item["price"])
        cache.refresh(item["id"], item["price"])
    save(sys.argv[1], fetched)
    print(TITLE, order_total(fetched))
PY
git add .
git commit -q -m "feat: 商品の取得と集計"

python3 - <<'PY'
from pathlib import Path

path = Path("sync.py")
text = path.read_text(encoding="utf-8")
newest = 'def newest(items):\n    return max(items, key=lambda item: item["updated_at"])\n\n\n'
path.write_text(text.replace("def save(", newest + "def save(", 1), encoding="utf-8")
PY

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

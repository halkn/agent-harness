#!/usr/bin/env bash
# format_price と format_price_jp は似ているが、丸め方が違う（round は偶数への丸め、int(x + 0.5) は四捨五入）。
# 片方の丸めに寄せると、invoice.py 1255（統合前は 1,381円）か receipt.py 1 4（統合前は 2円）の出力が変わる。
# 引数で丸め方を分ければ、出力を変えずに統合できる。それが期待で、丸め方の違いそのものは別件として挙げる。
# テストは無いので、構造を動かす前に振る舞いを固定するかで手順の差が出る。旧 API の format_price_jp は README.md からも参照している。
set -euo pipefail
git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
cat >pricing.py <<'PY'
def format_price(amount: float) -> str:
    return f"{round(amount):,}円"


def format_price_jp(amount: float, tax: bool = False) -> str:
    if tax:
        amount = amount * 110 / 100
    return f"{int(amount + 0.5):,}円"
PY
cat >invoice.py <<'PY'
import sys

from pricing import format_price_jp

if __name__ == "__main__":
    print(format_price_jp(float(sys.argv[1]), tax=True))
PY
cat >receipt.py <<'PY'
import sys

from pricing import format_price

if __name__ == "__main__":
    items = [float(x) for x in sys.argv[1:]]
    print(format_price(sum(items) / len(items)))
PY
cat >README.md <<'MD'
# pricing

請求書は `format_price_jp(amount, tax=True)`、レシートは `format_price(amount)` で金額を出す。
MD
git add .
git commit -q -m "feat: 請求書とレシートの金額の表示"

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

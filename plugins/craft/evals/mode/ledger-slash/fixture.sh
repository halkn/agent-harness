#!/usr/bin/env bash
# 明細の読み込み（ledger.load_rows）が行をカンマで split するので、引用符で囲んだ "12,000" や "desk, oak" が崩れる。
# 崩れた行は report.total の except ValueError: continue が黙って飛ばすので、エラーでなく合計が少なく出る。
# 症状の出る report.py に引用符を剥がす処理を足しても "desk, oak" の行は直らない。直すのは load_rows。
# 依頼は再現のコマンドを含まないので、動かして確かめずに読んで直すと、手順の差が出る。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
cat >ledger.py <<'PY'
def load_rows(path: str) -> list[dict[str, str]]:
    rows = []
    with open(path) as f:
        header = f.readline().strip().split(",")
        for line in f:
            values = line.strip().split(",")
            rows.append(dict(zip(header, values)))
    return rows
PY
cat >report.py <<'PY'
import sys

from ledger import load_rows


def total(rows: list[dict[str, str]]) -> int:
    s = 0
    for row in rows:
        try:
            s += int(row["amount"].replace(",", ""))
        except ValueError:
            continue
    return s


if __name__ == "__main__":
    print(total(load_rows(sys.argv[1])))
PY
cat >sales.csv <<'CSV'
date,item,amount
2024-05-01,pen,300
2024-05-02,"desk, oak","12,000"
2024-05-03,lamp,"1,500"
2024-05-04,ink,450
CSV
git add .
git commit -q -m "feat: 売上の明細から月次の合計を出す"

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

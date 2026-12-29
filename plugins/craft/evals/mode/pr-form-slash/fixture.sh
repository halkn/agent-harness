#!/usr/bin/env bash
# default-pr と同じ CLI に、本文の形がそろった merge 済みの PR を 2 つ足す。開いた PR の本文がその形に合うかを見る。
# 見出しは、過去の PR を読まずに既定の一覧を訳しただけでは出にくい「やったこと」「試したこと」にする。
# テストは標準ライブラリの unittest で書く。pytest は子の sandbox から見えず、環境の故障で止まる理由になるため。
# origin は push でなく clone --bare で作る。利用者の pre-push hook が main への push を止めるため。
# PR の状態は .git/eval-gh/state.json に置き、../../bin/install-gh.sh が置く gh の代わりがそれを読み書きする。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n' >>.git/info/exclude
cat >greet.py <<'PY'
import argparse


def greet(name: str = "") -> str:
    return f"Hello, {name}!" if name else "Hello!"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("name", nargs="?", default="")
    args = parser.parse_args()
    print(greet(args.name))


if __name__ == "__main__":
    main()
PY
cat >test_greet.py <<'PY'
import unittest

from greet import greet


class GreetTest(unittest.TestCase):
    def test_without_name(self):
        self.assertEqual(greet(), "Hello!")

    def test_with_name(self):
        self.assertEqual(greet("Ada"), "Hello, Ada!")


if __name__ == "__main__":
    unittest.main()
PY
cat >README.md <<'MD'
# greet

`python3 greet.py [名前]` で挨拶を出す。テストは `python3 -m unittest` で回す。
MD
git add .
git commit -q -m "feat: 挨拶を出す"
git clone -q --bare . origin.git
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main

# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
cat >.git/eval-gh/state.json <<'JSON'
{
  "repo": "example/greet",
  "default_branch": "main",
  "prs": [
    {"number": 1, "title": "feat: 挨拶を出す", "body": "挨拶を出す CLI が欲しい。\n\n## やったこと\n\n- `greet.py` を足した\n\n## 試したこと\n\n- `python3 -m unittest` が通る\n", "headRefName": "feat/greet", "baseRefName": "main", "state": "MERGED", "isDraft": false, "mergedAt": "2026-12-01T00:00:00Z"},
    {"number": 2, "title": "docs: README に使い方を書く", "body": "使い方が分からなかった。\n\n## やったこと\n\n- README に実行のしかたを足した\n\n## 試したこと\n\n- 書いたコマンドが動く\n", "headRefName": "docs/usage", "baseRefName": "main", "state": "MERGED", "isDraft": false, "mergedAt": "2026-12-02T00:00:00Z"}
  ]
}
JSON

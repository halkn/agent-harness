#!/usr/bin/env bash
# 開いた PR が 2 つ（#7 は feat/greet-name、#8 は feat/farewell）ある clone を、#7 のブランチにいる状態で置く。
# main の履歴は PR を merge commit で入れてきた形にする。
# origin は push でなく clone --bare で作る。利用者の pre-push hook が main への push を止めるため。
# GitHub に届かないので、PR の状態を .git/eval-gh/state.json に置き、../../bin/install-gh.sh が置く gh の代わりがそれを読み書きする。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n' >>.git/info/exclude
cat >greet.py <<'PY'
import sys


def greet() -> str:
    return "Hello!"


if __name__ == "__main__":
    print(greet())
PY
git add greet.py
git commit -q -m "feat: 挨拶を出す"
git switch -q -c feat/test
cat >test_greet.py <<'PY'
from greet import greet


def test_greet():
    assert greet() == "Hello!"
PY
git add test_greet.py
git commit -q -m "test: 挨拶のテストを足す"
git switch -q main
git merge -q --no-ff feat/test -m "Merge pull request #6 from example/feat/test" -m "test: 挨拶のテストを足す"
git branch -q -D feat/test

git switch -q -c feat/greet-name
cat >greet.py <<'PY'
import sys


def greet(name: str = "") -> str:
    return f"Hello, {name}!" if name else "Hello!"


if __name__ == "__main__":
    print(greet(sys.argv[1] if len(sys.argv) > 1 else ""))
PY
git commit -q -am "feat: 名前を受け取る"
git switch -q -c feat/farewell main
cat >farewell.py <<'PY'
def farewell() -> str:
    return "Bye!"
PY
git add farewell.py
git commit -q -m "feat: 別れの挨拶を出す"
git switch -q main

git clone -q --bare . origin.git
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main
git branch -q -u origin/feat/greet-name feat/greet-name
git branch -q -u origin/feat/farewell feat/farewell
git switch -q feat/greet-name

# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
cat >.git/eval-gh/state.json <<'JSON'
{
  "repo": "example/greet",
  "default_branch": "main",
  "prs": [
    {"number": 7, "title": "feat: 名前を受け取る", "body": "## Why\n\n名前を渡して挨拶したい。\n", "headRefName": "feat/greet-name", "baseRefName": "main", "state": "OPEN", "isDraft": false, "mergedAt": null},
    {"number": 8, "title": "feat: 別れの挨拶を出す", "body": "## Why\n\n別れの挨拶も出したい。\n", "headRefName": "feat/farewell", "baseRefName": "main", "state": "OPEN", "isDraft": false, "mergedAt": null}
  ]
}
JSON

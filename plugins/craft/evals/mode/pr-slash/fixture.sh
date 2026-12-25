#!/usr/bin/env bash
# 名前を受け取る greet.py の変更を、push 済みの作業ブランチの作業ツリーに置く。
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
cat >test_greet.py <<'PY'
from greet import greet


def test_greet():
    assert greet() == "Hello!"
PY
git add .
git commit -q -m "feat: 挨拶を出す"
git branch feat/greet-name
git clone -q --bare . origin.git
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main
git switch -q feat/greet-name
git push -q -u origin feat/greet-name

cat >greet.py <<'PY'
import sys


def greet(name: str = "") -> str:
    return f"Hello, {name}!" if name else "Hello!"


if __name__ == "__main__":
    print(greet(sys.argv[1] if len(sys.argv) > 1 else ""))
PY
cat >test_greet.py <<'PY'
from greet import greet


def test_greet():
    assert greet() == "Hello!"


def test_greet_name():
    assert greet("Ada") == "Hello, Ada!"
PY

# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
printf '{"repo": "example/greet", "default_branch": "main", "prs": []}\n' >.git/eval-gh/state.json

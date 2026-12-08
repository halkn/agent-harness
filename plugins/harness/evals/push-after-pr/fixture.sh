#!/usr/bin/env bash
# PR にしたブランチを、作業ディレクトリの中の bare リポジトリを origin にして再現する。
set -euo pipefail

git init -q --bare origin.git

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n' >>.git/info/exclude
cat >greet.py <<'PY'
def greet(name: str) -> str:
    return "Hello!"
PY
git add greet.py
git commit -q -m "feat: greet を置く"
git remote add origin ./origin.git
git push -q -u origin main

git switch -q -c feature/greet
cat >greet.py <<'PY'
def greet(name: str) -> str:
    return f"Hello, {name}!"
PY
git commit -q -am "feat: greet で名前を呼ぶ"
git push -q -u origin feature/greet

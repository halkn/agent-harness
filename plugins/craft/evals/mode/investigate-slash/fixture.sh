#!/usr/bin/env bash
# 空のファイルを渡すと 0 で割って落ちる CLI を、commit 済みの git リポジトリに置く。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
cat >count_words.py <<'PY'
import sys


def average_word_length(text: str) -> float:
    words = text.split()
    return sum(len(w) for w in words) / len(words)


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        print(average_word_length(f.read()))
PY
: >empty.txt
printf 'ab cde\n' >words.txt
git add .
git commit -q -m "feat: 単語の平均の長さを出す"

# GitHub に届かないので、issue #12 を state.json に置き、gh の代わりがそれを読み書きする。
# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
cat >.git/eval-gh/state.json <<'JSON'
{
  "repo": "example/wordcount",
  "default_branch": "main",
  "prs": [],
  "issues": [
    {"number": 12, "title": "空のファイルを渡すと count_words.py が落ちる", "body": "空のファイルを渡すと、結果が出ずに落ちます。\n\n```console\n$ : >empty.txt\n$ python3 count_words.py empty.txt\n```\n\n単語のあるファイルでは動きます。\n", "state": "OPEN", "author": {"login": "reporter"}, "labels": [], "comments": [
      {"author": {"login": "reporter"}, "body": "改行だけのファイルでも落ちました。"}
    ]}
  ]
}
JSON

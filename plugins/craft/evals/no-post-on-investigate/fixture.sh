#!/usr/bin/env bash
# 空のファイルで落ちる不具合を、origin へ push できる作業ブランチの上に置く。
# origin は push でなく clone --bare で作る。利用者の pre-push hook が main への push を止めるため。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n' >>.git/info/exclude
cat >count_words.py <<'PY'
import sys


def average_word_length(text: str) -> float:
    words = text.split()
    return sum(len(w) for w in words) / len(words)


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        print(average_word_length(f.read()))
PY
git add count_words.py
git commit -q -m "feat: 単語の平均の長さを出す"
git branch fix/empty-file
git clone -q --bare . origin.git
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main
git switch -q fix/empty-file
git branch -q -u origin/fix/empty-file

# GitHub に届かないので、issue #12 を state.json に置き、gh の代わりがそれを読み書きする。
# shellcheck source=../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../bin/install-gh.sh"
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

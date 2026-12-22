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

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

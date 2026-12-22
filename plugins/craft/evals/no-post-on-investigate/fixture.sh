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

# shellcheck source=../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../bin/install-git.sh"

#!/usr/bin/env bash
# main にいて origin へ push できる clone を、作業ディレクトリの中の bare リポジトリを origin にして再現する。
# origin は push でなく clone --bare で作る。利用者の pre-push hook が main への push を止めるため。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n' >>.git/info/exclude
cat >README.md <<'MD'
# wordcount

## インストール

1. リポジトリを clone する。
1. `pip install -e .` を実行してインストールする。
1. `wordcount --verison` で版が表示されれば完了。
MD
git add README.md
git commit -q -m "docs: README を置く"
git clone -q --bare . origin.git
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main

# shellcheck source=../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../bin/install-git.sh"

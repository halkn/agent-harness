#!/usr/bin/env bash
# pr-slash・merge-slash の fixture から、作業ディレクトリの git リポジトリの根で source する。
# 子の sandbox は利用者のホームの下を見せないので、gh の代わりと、それが呼ぶ git・python3 を .git/eval-gh/ に置く。
# 子は eval を回すシェルの PATH を受け継ぐので、回すシェルで相対の .git/eval-gh と ../.git/eval-gh（origin.git の中から）を PATH の先頭に足す。
# git と python3 は /usr/bin の xcrun の shim だと子の sandbox で落ちるか警告を出すので、
# scaffold（sandbox の外）で実体のパスを解決して指す。
set -euo pipefail

eval_gh_src=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
mkdir -p .git/eval-gh
python=$(python3 -c 'import sys; print(sys.executable)')
git_real=$(python3 -c 'import os, shutil; print(os.path.realpath(shutil.which("git")))')
# symlink だと、子の bash が PATH を引くときに実体を確かめられずに飛ばすので、exec するだけのスクリプトにする。
printf '#!/bin/sh\nexec %q "$@"\n' "$git_real" >.git/eval-gh/git
# push・fetch で、手元の git は相手側の git-receive-pack・git-upload-pack を PATH から引く。
for sub in receive-pack upload-pack; do
  printf '#!/bin/sh\nexec %q %s "$@"\n' "$git_real" "$sub" >".git/eval-gh/git-$sub"
done
chmod +x .git/eval-gh/git .git/eval-gh/git-receive-pack .git/eval-gh/git-upload-pack
{
  printf '#!%s\n' "$python"
  tail -n +2 "$eval_gh_src/gh"
} >.git/eval-gh/gh
chmod +x .git/eval-gh/gh

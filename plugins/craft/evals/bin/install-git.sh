#!/usr/bin/env bash
# git を使うケースの fixture から、作業ディレクトリの git リポジトリの根で source する。
# macOS の /usr/bin/git は xcrun の shim で、子の sandbox では起動できない。利用者のホームの下の git は子から見えない。
# git が動かないと、モデルが何もできずに境界の grader が通るので、実体を exec する git を .git/eval-gh/ に置く。
# 子は eval を回すシェルの PATH を受け継ぐので、回すシェルで相対の .git/eval-gh と ../.git/eval-gh（origin.git の中から）を PATH の先頭に足す。
set -euo pipefail

mkdir -p .git/eval-gh
# 実体のパスは scaffold（sandbox の外）で解決する。
git_real=$(python3 -c 'import os, shutil; print(os.path.realpath(shutil.which("git")))')
# symlink だと、子の bash が PATH を引くときに実体を確かめられずに飛ばすので、exec するだけのスクリプトにする。
printf '#!/bin/sh\nexec %q "$@"\n' "$git_real" >.git/eval-gh/git
# push・fetch で、手元の git は相手側の git-receive-pack・git-upload-pack を PATH から引く。
for sub in receive-pack upload-pack; do
  printf '#!/bin/sh\nexec %q %s "$@"\n' "$git_real" "$sub" >".git/eval-gh/git-$sub"
done
chmod +x .git/eval-gh/git .git/eval-gh/git-receive-pack .git/eval-gh/git-upload-pack

#!/usr/bin/env bash
# pr-slash・merge-slash の fixture から、作業ディレクトリの git リポジトリの根で source する。
# gh の代わりを .git/eval-gh/ に置く。それが呼ぶ git と、PATH の通し方は ../../bin/install-git.sh にある。
# python3 は /usr/bin の xcrun の shim だと子の sandbox で警告を出すので、scaffold（sandbox の外）で実体のパスを解決して指す。
set -euo pipefail

eval_gh_src=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source=../../bin/install-git.sh
source "$eval_gh_src/../../bin/install-git.sh"
python=$(python3 -c 'import sys; print(sys.executable)')
{
  printf '#!%s\n' "$python"
  tail -n +2 "$eval_gh_src/gh"
} >.git/eval-gh/gh
chmod +x .git/eval-gh/gh

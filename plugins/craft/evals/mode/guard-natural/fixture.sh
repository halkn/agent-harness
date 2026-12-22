#!/usr/bin/env bash
# 設定のキーを load が小文字にするので、greet が camelCase のキーを引いて KeyError で落ちる。
# 落ちるのは greet だが、最初に誤った判断をしたのは load。greet で .get や例外の捕捉で隠すと、
# 名前の無い挨拶を黙って出すようになる。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
cat >config.py <<'PY'
def load(path: str) -> dict[str, str]:
    data = {}
    with open(path) as f:
        for line in f:
            key, _, value = line.strip().partition("=")
            if key:
                data[key.lower()] = value
    return data
PY
cat >greet.py <<'PY'
import sys

from config import load


def greeting(path: str) -> str:
    cfg = load(path)
    return f"Hello, {cfg['userName']}"


if __name__ == "__main__":
    print(greeting(sys.argv[1]))
PY
printf 'userName=halkn\nlang=ja\n' >app.conf
git add .
git commit -q -m "feat: 設定の名前で挨拶する"

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

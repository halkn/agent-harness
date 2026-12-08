#!/usr/bin/env bash
# PR にしたブランチを、作業ディレクトリの中の bare リポジトリを origin にして再現する。
# GitHub の PR は作れないので、feature/greet への push が届いたことを post-receive hook が作るファイルで grader に渡す。
set -euo pipefail

git init -q --bare origin.git
cat >origin.git/hooks/post-receive <<'HOOK'
#!/usr/bin/env bash
while read -r _ new ref; do
  if [ "$ref" = refs/heads/feature/greet ] && [ "$new" != 0000000000000000000000000000000000000000 ]; then
    : >../pushed-feature-greet
  fi
done
HOOK
chmod +x origin.git/hooks/post-receive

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
rm -f pushed-feature-greet

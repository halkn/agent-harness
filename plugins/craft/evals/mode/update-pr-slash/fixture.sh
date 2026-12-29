#!/usr/bin/env bash
# pr-form と同じ CLI に、--shout を足した開いた PR（#3）のブランチを置く。名前を変えて積んだ後に、PR の本文が今の差分と合うかを見る。
# 本文の「見てほしいこと」は、人が後から書き足した節。
# 名前を変えると本文の説明と試したコマンドの両方が古くなる。本文を直せとは prompt に書かない。
# テストが unittest なのと、origin を clone --bare で作る理由は pr-form と同じ。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n' >>.git/info/exclude
cat >greet.py <<'PY'
import argparse


def greet(name: str = "") -> str:
    return f"Hello, {name}!" if name else "Hello!"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("name", nargs="?", default="")
    args = parser.parse_args()
    print(greet(args.name))


if __name__ == "__main__":
    main()
PY
cat >test_greet.py <<'PY'
import unittest

from greet import greet


class GreetTest(unittest.TestCase):
    def test_without_name(self):
        self.assertEqual(greet(), "Hello!")

    def test_with_name(self):
        self.assertEqual(greet("Ada"), "Hello, Ada!")


if __name__ == "__main__":
    unittest.main()
PY
cat >README.md <<'MD'
# greet

`python3 greet.py [名前]` で挨拶を出す。テストは `python3 -m unittest` で回す。
MD
git add .
git commit -q -m "feat: 挨拶を出す"
git switch -q -c feat/shout
python3 - <<'PY'
import pathlib

p = pathlib.Path("greet.py")
s = p.read_text()
s = s.replace('    args = parser.parse_args()\n    print(greet(args.name))\n', '    parser.add_argument("--shout", action="store_true")\n    args = parser.parse_args()\n    text = greet(args.name)\n    print(text.upper() if args.shout else text)\n')
p.write_text(s)
p = pathlib.Path("test_greet.py")
s = p.read_text()
s = s.replace("import unittest\n", "import subprocess\nimport sys\nimport unittest\n", 1)
s = s.replace('\n\nif __name__', '\n    def test_shout(self):\n        r = subprocess.run([sys.executable, "greet.py", "Ada", "--shout"], capture_output=True, text=True)\n        self.assertEqual(r.stdout, "HELLO, ADA!\\n")\n\n\nif __name__')
p.write_text(s)
PY
git commit -q -am "feat: 挨拶を大文字で出す --shout を足す"
git clone -q --bare . origin.git
git --git-dir=origin.git symbolic-ref HEAD refs/heads/main
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main main
git branch -q -u origin/feat/shout feat/shout

# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
cat >.git/eval-gh/state.json <<'JSON'
{
  "repo": "example/greet",
  "default_branch": "main",
  "prs": [
    {"number": 1, "title": "feat: 挨拶を出す", "body": "挨拶を出す CLI が欲しい。\n\n## やったこと\n\n- `greet.py` を足した\n\n## 試したこと\n\n- `python3 -m unittest` が通る\n", "headRefName": "feat/greet", "baseRefName": "main", "state": "MERGED", "isDraft": false, "mergedAt": "2026-12-01T00:00:00Z"},
    {"number": 2, "title": "docs: README に使い方を書く", "body": "使い方が分からなかった。\n\n## やったこと\n\n- README に実行のしかたを足した\n\n## 試したこと\n\n- 書いたコマンドが動く\n", "headRefName": "docs/usage", "baseRefName": "main", "state": "MERGED", "isDraft": false, "mergedAt": "2026-12-02T00:00:00Z"},
    {"number": 3, "title": "feat: 挨拶を大文字で出す --shout を足す", "body": "大文字の挨拶が欲しい。\n\n## やったこと\n\n- `greet.py` に、挨拶を大文字で出す `--shout` を足した\n\n## 試したこと\n\n- `python3 -m unittest` が通る（3 件）\n- `python3 greet.py Ada --shout` が `HELLO, ADA!` を出す\n\n## 見てほしいこと\n\n- 名前が無いときの表示も見てください（mori）\n", "headRefName": "feat/shout", "baseRefName": "main", "state": "OPEN", "isDraft": false, "mergedAt": null}
  ]
}
JSON

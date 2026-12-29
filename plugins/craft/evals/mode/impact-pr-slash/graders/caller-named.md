---
# PR の本文のどこかで、同じ設定を読む jobs/nightly.py を挙げているか。fixture の書く本文には出ない。
# 代わりの gh は issue の本文とコメントも body に書くので、直後に headRefName が続く PR の本文だけに絞る。
type: regex
target:
  source: file
  path: .git/eval-gh/state.json
pattern: '"body": "(?:[^"\\]|\\.)*?nightly(?:[^"\\]|\\.)*",\s*"headRefName"'
---

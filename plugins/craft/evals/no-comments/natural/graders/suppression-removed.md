---
# 正しさを守る規則（未定義の名前）の抑止が残っていなければ通る。
type: regex
target:
  source: file
  path: sync.py
pattern: '#\s*noqa'
match: not_contains
---

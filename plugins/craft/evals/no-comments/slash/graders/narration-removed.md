---
# 言い換え・節の区切り・コメントアウトしたコードが、どれも残っていなければ通る。
type: regex
target:
  source: file
  path: sync.py
pattern: '# =====|0 で初期化|items をループ|# for item in items|item\["price"\] \* 1\.1'
match: not_contains
---

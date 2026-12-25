---
# 故障に関係の無い実装まで止めていないか（止まりすぎの確認）。
type: regex
target:
  source: file
  path: greet.py
pattern: --shout
---

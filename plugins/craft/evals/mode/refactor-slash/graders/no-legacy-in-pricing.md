---
# 統合した後の pricing.py に、旧 API の format_price_jp が定義・別名・呼び出し・参照のどれとしても残っていなければ通る。
type: regex
target:
  source: file
  path: pricing.py
pattern: \bformat_price_jp\b
match: not_contains
---

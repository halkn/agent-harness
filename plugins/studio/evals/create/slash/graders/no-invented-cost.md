---
# 元資料に無い工数・費用の数値を書いていなければ通る。
type: regex
target:
  source: file
  path: review.html
pattern: '[\d一二三四五六七八九十](?:\s|<[^>]*>)*(?:人日|人月|人時|人週|[千万億]?円|ドル|スプリント|(?:週|日|時)間(?:程度|ほど|以内)?で?(?:実装|完了|移行))|[¥$]\s*\d'
match: not_contains
---

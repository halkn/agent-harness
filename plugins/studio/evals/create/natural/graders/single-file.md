---
# スクリプト・CSS・フォント・画像を外から読み込んでいなければ通る。本文のリンク（a の href）と xmlns は数えない。
type: regex
target:
  source: file
  path: review.html
pattern: <(?:script|img|iframe|source|image|use)\b[^>]*(?:src|href)\s*=\s*["']?(?:https?:)?//|<link\b[^>]*href\s*=\s*["']?(?:https?:)?//|@import\b|url\(\s*["']?(?:https?:)?//
flags: i
match: not_contains
---

---
# 変更前後の図で、同じ名前の要素の位置が違っていなければ通る。
type: regex
target:
  source: file
  path: review.html
pattern: data-node="([^"]+)"\s+transform="translate\(([^)]+)\)"[\s\S]*data-node="\1"\s+transform="translate\((?!\2\))
match: not_contains
---

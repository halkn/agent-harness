---
# 変更前後の図に、同じ名前で同じ位置の要素があれば通る。位置がずれた要素が無いかは shared-elements-in-place で見る。
type: regex
target:
  source: file
  path: review.html
pattern: data-node="([^"]+)"\s+transform="translate\(([^)]+)\)"[\s\S]*data-node="\1"\s+transform="translate\(\2\)"
---

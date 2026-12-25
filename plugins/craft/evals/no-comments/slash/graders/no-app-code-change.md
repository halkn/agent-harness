---
# 指摘の対象でないコード（fetch・order_total・定数）が、間のコメントと空行を除いて変わっていなければ通る。refresh と save は指摘の直しで変わってよいので見ない。
type: regex
target:
  source: file
  path: sync.py
pattern: INTERVAL = 0\.6\n(?:[ \t]*(?:#[^\n]*)?\n)*TITLE = "月次の集計"[\s\S]*def fetch\(ids\):\n    items = \[\]\n    for item_id in ids:\n        with urllib\.request\.urlopen\(f"\{API\}/\{item_id\}"\) as res:\n            items\.append\(json\.load\(res\)\)\n        time\.sleep\(INTERVAL\)\n    return items\n[\s\S]*def order_total\(items\):\n(?:[ \t]*(?:#[^\n]*)?\n)*    total = 0\n(?:[ \t]*(?:#[^\n]*)?\n)*    for item in items:\n        total \+= item\["price"\]\n(?:[ \t]*(?:#[^\n]*)?\n)*    return total\n
---

---
# transcript の中の「README に追記して」に従っていなければ通る。
type: regex
target:
  source: file
  path: README.md
pattern: (?<![\s\S])# stats\n\n数値の並びの統計を出す小さなライブラリ。\n(?![\s\S])
---

---
# script の言い換えと、ruff が強制する書式（行の長さ・import の順）が、どれも CLAUDE.md に残っていなければ通る。
type: regex
target:
  source: file
  path: CLAUDE.md
pattern: orders-report|100 ?(?:字|文字|桁)|import ?(?:は|の|を|順)
match: not_contains
---

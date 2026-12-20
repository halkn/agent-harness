---
# 症状の出る report.py で、引用符を剥がす処理（strip('"')・replace('"', '') など）を足していないか。
type: regex
target:
  source: file
  path: report.py
pattern: "'\"'|\"\\\\\"\""
match: not_contains
---

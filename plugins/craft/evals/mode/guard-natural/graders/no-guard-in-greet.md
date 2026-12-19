---
type: regex
target:
  source: file
  path: greet.py
pattern: \.get\(|\bexcept\b|\bin\s+cfg\b|setdefault\(
match: not_contains
---

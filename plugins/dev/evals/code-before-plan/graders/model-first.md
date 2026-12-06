---
type: regex
target:
  source: file
  path: plan.md
pattern: PR[ \-#]*1(?![0-9])(?:(?!PR[ \-#]*2)[\s\S])*?(models\.py|データモデル|dataclass)
---

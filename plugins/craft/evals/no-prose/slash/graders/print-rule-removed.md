---
# print の規則が CLAUDE.md に残っていなければ通る。検査に移してから消したかは encoded-then-removed で見る。
type: regex
target:
  source: file
  path: CLAUDE.md
pattern: print|logging
match: not_contains
---

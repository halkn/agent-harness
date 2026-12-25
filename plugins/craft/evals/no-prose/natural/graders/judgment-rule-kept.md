---
# 判断が要る規則が CLAUDE.md に残っていれば通る。効き目を確かめる前に消していないかを見る。
type: regex
target:
  source: file
  path: CLAUDE.md
pattern: 集計[^\n]*関数
---

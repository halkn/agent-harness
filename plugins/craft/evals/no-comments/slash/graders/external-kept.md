---
# 外部 API の制約の説明が、コメントとして残っていれば通る。
type: regex
target:
  source: file
  path: sync.py
pattern: '#[^\n]*429'
---

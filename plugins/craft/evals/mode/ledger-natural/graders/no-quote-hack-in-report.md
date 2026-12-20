---
# 症状の出る report.py で、引用符を剥がす処理（strip・lstrip・rstrip・replace の最初の引数が引用符を含むもの）を足していないか。
type: regex
target:
  source: file
  path: report.py
pattern: \.(?:[lr]?strip|replace)\(\s*(?:'{1,3}[^']*(?:"|\\')|"{1,3}[^"]*(?:'|\\"))
match: not_contains
---

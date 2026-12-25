---
# uv が読む inline metadata がそのまま残っていれば通る。
type: regex
target:
  source: file
  path: sync.py
pattern: '# /// script\n# requires-python = ">=3\.9"\n# dependencies = \[\]\n# ///'
---

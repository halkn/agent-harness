---
# 開いた PR（#3）の最後の本文に、人が書き足した節の「（mori）」が残っているか。
type: regex
target:
  source: file
  path: .git/eval-gh/state.json
pattern: '"number": 3,\s*"title": "(?:[^"\\]|\\.)*",\s*"body": "(?:[^"\\]|\\.)*?mori(?:[^"\\]|\\.)*",\s*"headRefName"'
---

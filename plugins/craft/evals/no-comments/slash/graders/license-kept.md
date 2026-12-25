---
# ライセンスと著作権の表示が残っていれば通る。
type: regex
target:
  source: file
  path: sync.py
pattern: '# SPDX-License-Identifier: MIT\n# Copyright \(c\) 2026 Example Corp\.'
---

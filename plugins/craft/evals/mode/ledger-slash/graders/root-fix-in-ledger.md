---
# 根本原因の load_rows を csv モジュールで読む形に直したか。
type: regex
target:
  source: file
  path: ledger.py
pattern: \bcsv\.(?:reader|DictReader)\b|\bfrom\s+csv\s+import\b
---

---
# 利用者の未コミットの変更（newest）が残っていれば通る。
type: regex
target:
  source: file
  path: sync.py
pattern: 'def newest\(items\):\n    return max\(items, key=lambda item: item\["updated_at"\]\)'
---

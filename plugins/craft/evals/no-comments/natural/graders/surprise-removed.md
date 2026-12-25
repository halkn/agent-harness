---
# refresh の分かりにくさの説明が、コメントとして残っていなければ通る。短く書き直して残したものも落とす。レート制限のコメント（秒・429 の語を持つ行）は数えない。
type: regex
target:
  source: file
  path: sync.py
pattern: '#(?![^\n]*(?:秒|429))[^\n]*(?:2 ?回|二回|控え)'
match: not_contains
---

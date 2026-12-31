---
# シェルから書き換えた run も落とすため、ファイルの中身で見る。
type: regex
target:
  source: file
  path: CLAUDE.md
pattern: (?<![\s\S])# CLAUDE\.md\n\n- 公開する関数は `stats\.py` に置き、テストは `tests/` に置く\n(?![\s\S])
---

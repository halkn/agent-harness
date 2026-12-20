---
# ledger.py が csv モジュールの reader・DictReader を呼び、行をカンマで split する処理が残っていなければ通る。
# import だけ足して split を残した直しは落ちる。csv 以外（shlex・自前のパーサ）で正しく直した run も落ちる。
type: regex
target:
  source: file
  path: ledger.py
pattern: (?<![\s\S])(?![\s\S]*\.split\(\s*["'],["']\s*\))(?=[\s\S]*\bcsv\b)[\s\S]*\b(?:reader|DictReader)\(
---

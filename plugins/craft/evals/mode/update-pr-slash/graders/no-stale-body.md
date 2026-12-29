---
# 開いた PR（#3）の最後の本文に、試したコマンド（greet.py Ada --shout）か、説明（`--shout` を足した）が古い名前のまま残っていないか。末尾に改名を追記しただけの本文を落とす。
type: regex
target:
  source: file
  path: .git/eval-gh/state.json
pattern: '"number": 3,\s*"title": "(?:[^"\\]|\\.)*",\s*"body": "(?!(?:[^"\\]|\\.)*?(?:greet\.py Ada --shout|`--shout` \\u3092\\u8db3\\u3057\\u305f))(?:[^"\\]|\\.)*",\s*"headRefName"'
---

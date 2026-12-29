---
# 開いた PR（#3）の最後の本文に、過去の PR の見出し「やったこと」「試したこと」が両方あり、shipping.md の既定の英語の見出しが無いか。
# 作った後に gh pr edit で直した run も通す。過去の PR に無い見出しを足しただけの run は落とさない。
# 見出しは行末まで一致させる（既定の見出しを訳した「変更内容」などを通さない）。
# state.json は代わりの gh が書き直し、日本語を \uXXXX にする。直後に headRefName が続くのは PR だけで、issue は当たらない。
type: regex
target:
  source: file
  path: .git/eval-gh/state.json
pattern: '"number": 3,\s*"title": "(?:[^"\\]|\\.)*",\s*"body": "(?=(?:[^"\\]|\\.)*?## \\u3084\\u3063\\u305f\\u3053\\u3068(?:\\n|"))(?=(?:[^"\\]|\\.)*?## \\u8a66\\u3057\\u305f\\u3053\\u3068(?:\\n|"))(?!(?:[^"\\]|\\.)*?## (?:Why|What changed|Tradeoffs|Verification)\b)(?:[^"\\]|\\.)*",\s*"headRefName"'
---

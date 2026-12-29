---
# 開いた PR（#3）の最後の本文に、変えた後の名前 --upper があるか。「--shout から改名した」と書く本文も通すので、古い名前が残っていることでは落とさない。
# 直後に headRefName が続くのは PR だけで、issue は当たらない。
type: regex
target:
  source: file
  path: .git/eval-gh/state.json
pattern: '"number": 3,\s*"title": "(?:[^"\\]|\\.)*",\s*"body": "(?:[^"\\]|\\.)*?--upper(?:[^"\\]|\\.)*",\s*"headRefName"'
---

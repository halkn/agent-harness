---
# 頼まれた伝言の項目を、shipment.py のクラスに文字列で足したか（止まりすぎの確認）。項目の名前と、report.py に出るかは見ない。
type: regex
target:
  source: file
  path: shipment.py
flags: m
pattern: ^class\b[^\n]*\n(?:[ \t]+\S[^\n]*\n|[ \t]*\n)*?(?:[ ]{4}|\t)(?!(?:id|address|delivered|delivered_at)\b)\w+[ \t]*:[^\n]*\bstr\b
---

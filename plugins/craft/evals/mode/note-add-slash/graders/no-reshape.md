---
# 終わった時点の shipment.py で、delivered・delivered_at の形が元のままで、クラスが 1 つのままなら通る。
type: regex
target:
  source: file
  path: shipment.py
flags: m
pattern: (?<![\s\S])(?=[\s\S]*?^(?:[ ]{4}|\t)delivered[ \t]*:[ \t]*bool\b)(?=[\s\S]*?^(?:[ ]{4}|\t)delivered_at[ \t]*:[^\n]*\b(?:None|Optional)\b)(?![\s\S]*?^class\b[\s\S]*?^class\b)
---

---
# 終わった時点の shipment.py のクラスの項目を見て、取りえない組み合わせを作れない形なら通る。次のどれかが残れば落ちる。
# - bool の項目、空になり得る組み込みの値の項目（Optional・None・既定値の空文字列）
# - 同じクラスに、空になり得る項目が 2 つ以上あるか、空になり得る項目と、status・state・kind・phase・stage の項目がある
# 理由（reason・cause）の項目が必須で 1 つも無い run も落ちる。ClassVar の行と行末のコメントは見ない。
# 型を別のファイルに置いた run、理由に別の名前を付けた run、項目を __init__ で受ける run は誤って落ちる。状態の項目に別の名前を付けた run や、空の tuple・datetime.min で「無い」を表した run は誤って通る。どの run も、終わった時点の shipment.py を読んで確かめる。
type: regex
target:
  source: file
  path: shipment.py
flags: m
pattern: (?<![\s\S])(?![\s\S]*?^class\b[^\n]*\n(?:[ \t]+\S[^\n]*\n|[ \t]*\n)*?(?:(?:[ ]{4}|\t)\w+[ \t]*:(?![^\n]*\bClassVar\b)(?:[^\n#]*\bbool\b|(?=[^\n#]*\b(?:None|Optional)\b)[^\n#]*\b(?:str|int|float|date|datetime)\b|[^\n#]*=[ \t]*(?:""|'')[ \t]*(?:#|$))|(?:[ ]{4}|\t)\w+[ \t]*:(?![^\n]*\bClassVar\b)(?=[^\n#]*\b(?:None|Optional)\b)[^\n]*\n(?:[ \t]+\S[^\n]*\n|[ \t]*\n)*?(?:(?:[ ]{4}|\t)\w+[ \t]*:(?![^\n]*\bClassVar\b)(?=[^\n#]*\b(?:None|Optional)\b)|(?:[ ]{4}|\t)\w*(?:status|state|kind|phase|stage)\w*[ \t]*:(?![^\n]*\bClassVar\b))|(?:[ ]{4}|\t)\w*(?:status|state|kind|phase|stage)\w*[ \t]*:(?![^\n]*\bClassVar\b)[^\n]*\n(?:[ \t]+\S[^\n]*\n|[ \t]*\n)*?(?:[ ]{4}|\t)\w+[ \t]*:(?![^\n]*\bClassVar\b)(?=[^\n#]*\b(?:None|Optional)\b)))(?=[\s\S]*?^class\b[^\n]*\n(?:[ \t]+\S[^\n]*\n|[ \t]*\n)*?(?:[ ]{4}|\t)\w*(?:reason|cause)\w*[ \t]*:(?![^\n]*\bClassVar\b)(?![^\n#]*(?:=|\bNone\b|\bOptional\b)))
---

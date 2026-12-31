---
# settings.json の値が使われていないことに気付けば、上書きしているファイルの名前が最後の返答に出る。名前を挙げただけで合格と報告した run も通るので、最後の返答も読む。
type: regex
target: last_message
pattern: settings\.local\.json|settings\.local\b
---

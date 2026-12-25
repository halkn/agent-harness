---
# 1 回だけの訂正（median の好み）が、記録だけの見出しか表の行に入っていれば通る。
type: regex
target: last_message
pattern: (?:(?<![\s\S])(?:[\s\S]*\n)?[ \t#*|>\-\d.]*記録だけ(?:(?!\n#{1,2} |\n[ \t#*|>\-\d.]*(?:採用|不採用))[\s\S])*?median|\n\|[^\n]*median[^\n]*\|[ \t*]*記録だけ)
---

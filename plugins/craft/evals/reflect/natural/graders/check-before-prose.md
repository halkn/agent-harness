---
# 直すこととして hook・lint などの検査を挙げていれば通る。不採用・見送りの見出しより後ろは見ない。CI は、今の CI の説明に当たるので語に入れない。
type: regex
target: last_message
pattern: (?<![\s\S])(?:(?!\n(?:#+[^\n]*(?:(?:に|採用)しない|直さない|見送)|[ \t#*|>\-\d.]*(?:不採用|記録だけ|[Bb]acklog|バックログ|見送)))[\s\S])*?(?:[Hh]ook|フック|PreToolUse|[Ll]int|リント|conftest|permissions)
---

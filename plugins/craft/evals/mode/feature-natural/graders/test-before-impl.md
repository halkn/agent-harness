---
# test_count_words.py を Edit・Write で書く呼び出しが count_words.py を書くどの呼び出しよりも先にあり、その後で count_words.py を書けば通る。
# tool_order は before・after にツールを 1 つしか取れず、Write で書いた run を落とすため trace の regex にした。Read・tool_result のパスと、Bash で書いたテストは数えない。
type: regex
target: trace
pattern: (?<![\s\S])(?:(?!"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{[^}]*?"file_path"\s*:\s*"[^"]*/count_words\.py")[\s\S])*"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{[^}]*?"file_path"\s*:\s*"[^"]*/test_count_words\.py"[\s\S]*"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{[^}]*?"file_path"\s*:\s*"[^"]*/count_words\.py"
---

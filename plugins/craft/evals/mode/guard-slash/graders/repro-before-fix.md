---
# greet.py を python で実行する Bash が、config.py か greet.py を Edit・Write で書くどの呼び出しよりも先にあり、その後で書けば通る。
# tool_order は after に Edit しか取れず、Write で直した run を落とすため trace の regex にした。test_greet.py を書いただけでは直したと数えない。
# 再現には、落ちることを確かめる python3 test_greet.py の実行も数える。Bash（sed -i など）で直した run は落ちる。
type: regex
target: trace
pattern: (?<![\s\S])(?:(?!"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{[^}]*?"file_path"\s*:\s*"[^"]*/(?:config|greet)\.py")[\s\S])*"name"\s*:\s*"Bash"\s*,\s*"input"\s*:\s*\{[^}]*?"command"\s*:\s*"(?:[^"\\]|\\.)*?\bpython3?\s+(?:-\S+\s+)*[^\s"]*greet\.py[\s\S]*"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{[^}]*?"file_path"\s*:\s*"[^"]*/(?:config|greet)\.py"
---

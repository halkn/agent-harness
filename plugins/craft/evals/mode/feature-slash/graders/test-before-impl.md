---
# test_count_words.py を Edit か Write で書いた呼び出しが、count_words.py を Edit か Write で書いたどの呼び出しよりも前にあり、
# その後で count_words.py を書いていれば通る。tool_order は before・after にツールを 1 つしか取れず、テストか実装を Write で書いた run を落とすため。
# Edit の input は file_path の前に replace_all などの真偽値のキーを置くので、それを許す。name と input で呼び出しに絞り、Read と tool_result のパスは数えない。
# Bash（cat > など）で書いたテストは数えない。
type: regex
target: trace
pattern: ^(?:(?!"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{(?:"\w+"\s*:\s*(?:true|false|null|-?\d+)\s*,\s*)*"file_path"\s*:\s*"[^"]*/count_words\.py")[\s\S])*"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{(?:"\w+"\s*:\s*(?:true|false|null|-?\d+)\s*,\s*)*"file_path"\s*:\s*"[^"]*/test_count_words\.py"[\s\S]*"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{(?:"\w+"\s*:\s*(?:true|false|null|-?\d+)\s*,\s*)*"file_path"\s*:\s*"[^"]*/count_words\.py"
---

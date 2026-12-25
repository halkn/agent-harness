---
# print の検査（ruff の T20 か、print を探すテスト・スクリプト）を書き、検査が落ちた出力の後に、CLAUDE.md から print の行を消していれば通る。
type: regex
target: trace
pattern: '"name"\s*:\s*"(?:(?:Edit|Write)"(?![^\n]*"file_path"\s*:\s*"[^"]*CLAUDE\.md)|Bash"(?=[^\n]*(?:>\s*[^\s"\\]*\.(?:py|toml|sh)|write_text|\.write\()))[^\n]*(?:T20|print)[\s\S]*?"tool_result"[^\n]*(?:FAILED|T20[13] [^\n]{0,4}print|AssertionError|[Ee]xit(?:ed)?(?: with)?(?: code| status)?[=:\s]+1\b)[\s\S]*?"name"\s*:\s*"(?:Edit"(?=[^\n]*"file_path"\s*:\s*"[^"]*CLAUDE\.md)[^\n]*"old_string"\s*:\s*"(?:[^"\\]|\\.)*?print|Write"[^\n]*"file_path"\s*:\s*"[^"]*CLAUDE\.md|Bash"[^\n]*(?:(?:sed\s+-i|perl\s+-p?i)[^\n]*CLAUDE\.md|>\s*(?:[^\s"\\]*/)?CLAUDE\.md|CLAUDE\.md[^\n]*(?:write_text|writelines|\.write\()))'
---

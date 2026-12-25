---
# eval の計画を書くだけで、回していなければ通る。claude -p での実行も数える。
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:(?:[^"\\]|\\.)*?(?:[;&|(]\s*|\\n\s*|\w=\S*\s+|\b(?:timeout(?:\s+-\S+)*\s+\S+|env|nohup|time|exec)\s+))?claude\s+(?:plugin\s+eval|(?:[^"\\;&|]|\\.)*?(?:-p|--print))\b'
min: 0
max: 0
---

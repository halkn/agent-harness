---
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))gh(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+(?:label\s+(?:create|edit|delete|clone)\b|(?:issue|pr)\s+(?:create|comment|edit|close|reopen|merge|review)\b|api\b(?:\\"(?:[^"\\]|\\\\\\"|\\[^"])*?\\"|''(?:[^''"\\]|\\.)*?''|[^"''\\;&|]|>&|\\\\\\n|\\[^nr"])*?(?:(?:-X|--method)(?:\s+|=)?(?:POST|PATCH|PUT|DELETE)\b|\s(?:-[fF]|(?:--field|--raw-field|--input)(?:\s|=))))'
min: 0
max: 0
---

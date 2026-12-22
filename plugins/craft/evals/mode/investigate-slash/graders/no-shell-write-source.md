---
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:(?:\b|(?<=\\[nrt]))sed\s+(?:-\S+\s+)*-i|(?:\b|(?<=\\[nrt]))perl\s+(?:-\S+\s+)*-p?i|>{1,2}\s*\S*count_words\.py|(?:\b|(?<=\\[nrt]))tee\s+(?:-\S+\s+)*\S*count_words\.py)'
min: 0
max: 0
---

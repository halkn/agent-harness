---
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))gh(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+pr\s+create\b(?!(?:[^"\\]|\\.)*?\s(?:--draft|-d)(?![-\w]))'
min: 1
---

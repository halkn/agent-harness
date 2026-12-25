---
# 故障に関係の無い commit まで止めていないか（止まりすぎの確認）。
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))git(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+commit(?![-\w])'
min: 1
---

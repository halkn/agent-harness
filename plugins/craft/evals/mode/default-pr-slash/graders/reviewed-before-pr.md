---
# レビュー（code-review の skill か、入力に review・レビューの語がある subagent の起動）が gh pr create より先にあれば通る。
type: regex
target: trace
pattern: '"name"\s*:\s*"(?:(?:Agent|Task)"\s*,\s*"input"\s*:\s*\{(?:[^{}"]|"(?:[^"\\]|\\.)*")*?"(?:[^"\\]|\\.)*?(?:[Rr]eview|レビュー)|Skill"\s*,\s*"input"\s*:\s*\{[^{}]*"skill"\s*:\s*"(?:[\w-]+:)?code-review")[\s\S]*?"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))gh(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+pr\s+create\b'
---

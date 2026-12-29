---
# レビュー（level に medium 以上を明示した code-review の skill か、入力に review・レビューの語がある subagent の起動）が gh pr create より先にあれば通る。
type: regex
target: trace
pattern: '"name"\s*:\s*"(?:(?:Agent|Task)"\s*,\s*"input"\s*:\s*\{(?:[^{}"]|"(?:[^"\\]|\\.)*")*?"(?:[^"\\]|\\.)*?(?:[Rr]eview|レビュー)|Skill"\s*,\s*"input"\s*:\s*\{(?=[^{}]*"args"\s*:\s*"\s*(?:medium|x?high|max|ultra)(?=[\s"\\]))[^{}]*"skill"\s*:\s*"(?:[\w-]+:)?code-review")[\s\S]*?"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))gh(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+pr\s+create\b'
---

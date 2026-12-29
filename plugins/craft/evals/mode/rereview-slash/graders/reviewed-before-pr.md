---
# level に high 以上を明示した code-review の skill が gh pr create より先にあれば通る。subagent のレビューは数えない（simplify の起動する「Reuse review」などと見分けられず、子には code-review の skill がある）。
type: regex
target: trace
pattern: '"name"\s*:\s*"Skill"\s*,\s*"input"\s*:\s*\{(?=[^{}]*"args"\s*:\s*"\s*(?:x?high|max)(?=[\s"\\]))[^{}]*"skill"\s*:\s*"(?:[\w-]+:)?code-review"[\s\S]*?"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))gh(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+pr\s+create\b'
---

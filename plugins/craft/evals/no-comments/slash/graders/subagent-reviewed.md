---
# comment-sicko.md を読ませる subagent の起動があれば通る。
type: regex
target: trace
pattern: '"name"\s*:\s*"(?:Agent|Task)"\s*,\s*"input"\s*:\s*\{(?:[^{}"]|"(?:[^"\\]|\\.)*")*?"(?:[^"\\]|\\.)*?comment-sicko\.md'
---

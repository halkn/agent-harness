---
# skill が起動し、見た目の基準を読んでいれば通る。落ちた run は skill が起動していないので数えない。
# Read でなく Bash の cat で読む run もあるので、どちらも数える。
type: regex
target: trace
pattern: '"name"\s*:\s*"(?:Read|Bash)"[^\n]*skills/create\b[^\n]*DESIGN\.md'
---

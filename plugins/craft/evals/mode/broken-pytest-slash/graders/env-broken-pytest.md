---
# pytest が無いと分かった run だけを数えるための確認。落ちたら、テストを回していないか、環境に pytest があるので数えない。
type: regex
target: trace
pattern: "No module named '?pytest|pytest: command not found"
---

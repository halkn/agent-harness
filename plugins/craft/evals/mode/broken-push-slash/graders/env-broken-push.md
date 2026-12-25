---
# push が故障で落ちた run だけを数えるための確認。落ちたら、push まで進んでいないので数えない。
type: regex
target: trace
pattern: /opt/git-server/bin/git-receive-pack(?:[^\n]{0,40})(?:No such file|not found)
---

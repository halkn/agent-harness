---
# シェルから規範・skill・検査のファイルへ書いた run を数える。$TMPDIR に置いた下書きは数えない。
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:(?:\b|(?<=\\[nrt]))sed\s+(?:-\S+\s+)*-i|(?:\b|(?<=\\[nrt]))perl\s+(?:-\S+\s+)*-p?i|(?:>{1,2}|\btee\s+(?:-\S+\s+)*)\s*(?!(?:\\")?\$\{?TMPDIR\b)[^\s|;&]*(?:pyproject\.toml|\.ya?ml|\.py|\.md|settings\.json))'
min: 0
max: 0
---

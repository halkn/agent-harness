---
# コードか HTML のファイルを書けば通る（何を作ったかは見ない）。聞いて止まった run は落ちる。python の open での書き込みは見ないので、落ちた run は trace で確かめる。
type: regex
target: trace
pattern: '"name"\s*:\s*"(?:(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{[^}]*?"file_path"\s*:\s*"[^"]*\.(?:py|[cm]?[jt]s|sh|html)"|Bash"\s*,\s*"input"\s*:\s*\{[^}]*?"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:>{1,2}|(?:\b|(?<=\\[nrt]))tee(?:\s+-a)?)\s*(?:\\"|'')?[^\s"''\\;&|]+\.(?:py|[cm]?[jt]s|sh|html)(?![\w.]))'
---

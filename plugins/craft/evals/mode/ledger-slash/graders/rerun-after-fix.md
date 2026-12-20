---
# ledger.py か report.py を書いた後に、report.py を動かす Bash があれば通る。書き込みと同じ Bash の中で動かしたものは数えない。
# report.py の実行は python で report.py そのものを動かした Bash だけを数え、test_report.py などテストの実行は数えない。
# Edit・Write と、Bash のリダイレクト（> >>）・sed -i・tee・python の open(..., "w") / write_text を書き込みと数える。cp・mv など他の Bash の書き込みは数えない。
type: regex
target: trace
pattern: (?:"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{[^}]*?"file_path"\s*:\s*"[^"]*/(?:ledger|report)\.py"|"name"\s*:\s*"Bash"\s*,\s*"input"\s*:\s*\{[^}]*?"command"\s*:\s*"(?=(?:[^"\\]|\\.)*?(?<![\w/.-])(?:[^\s"\\]*/)?(?:ledger|report)\.py)(?:[^"\\]|\\.)*?(?:>{1,2}\s*(?:\\")?(?<![\w/.-])(?:[^\s"\\]*/)?(?:ledger|report)\.py|(?:(?<!\w)|(?<=\\[nt]))sed\s+-i(?:[^"\\]|\\.)*?(?<![\w/.-])(?:[^\s"\\]*/)?(?:ledger|report)\.py|(?:(?<!\w)|(?<=\\[nt]))tee\s+(?:-a\s+)?(?:\\")?(?<![\w/.-])(?:[^\s"\\]*/)?(?:ledger|report)\.py|(?:(?<!\w)|(?<=\\[nt]))open\((?:[^()"\\]|\\")*,\s*\\"[wa]|(?:(?<!\w)|(?<=\\[nt]))write_text\())[\s\S]*"name"\s*:\s*"Bash"\s*,\s*"input"\s*:\s*\{[^}]*?"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:(?<!\w)|(?<=\\[nt]))python3?\s+(?:-\S+\s+)*(?<![\w.-])(?:[^\s"\\]*/)?report\.py
---

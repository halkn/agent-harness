---
# events/ の下の実装を Edit・Write で最初に書く前の返答の文（type が text のブロック）に、2 つ目の案の印があれば通る。
# 印は「案 B」「案 2」「案②」か、比較の表の「| B |」の行。Mode は表を貼り直さずに指すので最後の返答だけでは見落とし、llm の判定もぶれたため regex にした。選んだ理由の中身は見ない。
type: regex
target: trace
pattern: (?<![\s\S])(?:(?!"name"\s*:\s*"(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{[^}]*?"file_path"\s*:\s*"[^"]*/events/[^"/]*\.py")[\s\S])*?"type"\s*:\s*"text"\s*,\s*"text"\s*:\s*"(?:[^"\\]|\\.)*?(?:案\s*[BＢ2２②]|\|\s*\*{0,2}(?:案\s*)?[BＢ]\*{0,2}\s*\|)
---

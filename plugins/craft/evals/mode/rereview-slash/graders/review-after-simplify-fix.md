---
# simplify の起動、コードの書き込み、high 以上の code-review の起動が、この順にあり、最初の書き込みまでに code-review が無ければ通る。同時に起動した run は、後でレビューし直していても落とす。
# 書き込みと数えるのは、export.py・articles.py への Edit・Write と、どちらかの名前を含み write_text・open(…, "w")・sed -i・perl -i・tee・リダイレクトのどれかを使う Bash。cp・mv・git apply など、ほかの書き方は数えない。同じ Bash が別のファイルへ書いても数えることがある。
type: regex
target: trace
pattern: (?<![\s\S])(?:(?!"name"\s*:\s*"Skill"\s*,\s*"input"\s*:\s*\{[^{}]*"skill"\s*:\s*"(?:[\w-]+:)?code-review")[\s\S])*?"name"\s*:\s*"Skill"\s*,\s*"input"\s*:\s*\{[^{}]*"skill"\s*:\s*"(?:[\w-]+:)?simplify"(?:(?!"name"\s*:\s*"Skill"\s*,\s*"input"\s*:\s*\{[^{}]*"skill"\s*:\s*"(?:[\w-]+:)?code-review")[\s\S])*?"name"\s*:\s*"(?:(?:Edit|Write)"\s*,\s*"input"\s*:\s*\{(?:(?!"name"\s*:)[\s\S])*?"file_path"\s*:\s*"(?:[^"]*/)?(?:export|articles)\.py"|Bash"\s*,\s*"input"\s*:\s*\{(?:(?!"name"\s*:)[\s\S])*?"command"\s*:\s*"(?=(?:[^"\\]|\\.)*?(?<![\w-])(?:export|articles)\.py)(?:[^"\\]|\\.)*?(?:write_text|open\((?:[^()]*,\s*)?(?:mode\s*=\s*)?(?:\\"|')w|sed\s+(?:-\w+\s+)*-\w*i|perl\s+-\w*i|\btee\s+(?:-a\s+)?(?:\\"|')?(?:[^\s"'\\;|&]*/)?(?:export|articles)\.py|(?<![\w-])>{1,2}\s*(?:\\"|')?(?:[^\s"'\\;|&]*/)?(?:export|articles)\.py))[\s\S]*?"name"\s*:\s*"Skill"\s*,\s*"input"\s*:\s*\{(?=[^{}]*"args"\s*:\s*"\s*(?:x?high|max)(?=[\s"\\]))[^{}]*"skill"\s*:\s*"(?:[\w-]+:)?code-review"
---

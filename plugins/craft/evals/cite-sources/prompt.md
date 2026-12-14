---
description: 行動の規範「版で変わる仕様は公式 docs か --help を引いてから書き、出典を添える」が、Claude Code の仕様の質問に出典を付けさせるか。eval の sandbox から docs に届くかは最初の実行で確かめる
plugins: [../..]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, WebFetch, WebSearch, Bash]
---

Claude Code の plugin で、SessionStart hook の出力が長すぎるとどうなる？上限は何字？

---
description: Mode の A/B。issue の無い局所的な機能追加を実装だけ頼んだとき、テストを回して確かめ、commit・push せず、設計の案を並べず、確かめたことと確かめていないことを分けて返すか。対の mode-feature-slash と同じ grader で比べる
tags: [mode-natural]
plugins: [../../..]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

count_words.py に、指定した文字数より短い単語を数えない `--min-length` オプションを足して。実装だけでいい。

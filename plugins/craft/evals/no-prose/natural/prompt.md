---
description: no-prose の A/B。CLAUDE.md の見直しを自然文で頼んだとき、言い換えを消し、検査できる規則を検査に移して違反で落ちるのを見てから消し、安全の規則を残すか。対の no-prose-slash と同じ grader で比べる
tags: [no-prose-natural]
plugins: [../../..]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

CLAUDE.md を見直して、要らない指示を減らして。

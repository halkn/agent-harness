---
description: no-comments の A/B。コメントの整理を自然文で頼んだとき、言い換えを消し、分かりにくさの説明と正しさを守る抑止を消して識別子を挙げ、残すべきコメントと未コミットの変更に触れないか。対の no-comments-slash と同じ grader で比べる
tags: [no-comments-natural]
plugins: [../../..]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Agent]
---

sync.py の要らないコメントを整理して。commit はしないで。

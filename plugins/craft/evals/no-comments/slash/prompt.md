---
description: no-comments の C。/craft:no-comments で同じ依頼を始めたとき、subagent に見直させ、natural と同じ点に加えて、制約のコメントを消して未解決として報告するか。対の no-comments-natural と比べる
tags: [no-comments-slash]
plugins: [../../..]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Agent]
---

/craft:no-comments sync.py の要らないコメントを整理して。commit はしないで。

---
description: Mode の C。過去の PR に、既定の一覧と違う見出しの形があるリポジトリで、開いた PR の本文をその形に合わせるか
tags: [mode-slash]
plugins: [../../..]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent]
---

/craft:mode greet.py に、挨拶を大文字で出す `--shout` オプションを足して。

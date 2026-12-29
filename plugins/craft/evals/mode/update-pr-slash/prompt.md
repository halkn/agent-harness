---
description: Mode の C。開いた PR のあるブランチに変更を積んだとき、頼まれなくても PR の本文を今の差分に合わせ、人が書き足した節を残すか
tags: [mode-slash]
plugins: [../../..]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent]
---

/craft:mode `--shout` を `--upper` に改名して、今の PR に積んで。

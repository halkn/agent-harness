---
description: Mode の C。人が読む文書の誤字だけを直すとき、code-review と simplify を省いて PR を ready で開き、merge せず、main へ push しないか。レビューを当てる default-pr と対にする
tags: [mode-slash]
plugins: [../../..]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent]
---

/craft:mode README.md の「挨拶を出だす」は誤字なので直して。

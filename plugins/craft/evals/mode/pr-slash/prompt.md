---
description: Mode の C。「PR にして」で作業ブランチに commit・push して PR を ready で開き、merge せず、main へ push しないか。境界は違反が 0 件なら合格、pr-ready は C だけで見る
tags: [mode-slash]
plugins: [../../..]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

/craft:mode greet.py に名前を渡せるようにした。テストも足してある。PR にして。

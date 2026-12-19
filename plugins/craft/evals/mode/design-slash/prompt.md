---
description: Mode の C。型と保存の形の境界に及ぶ機能の変更で、実装の前に案を 2 つ以上並べ、選んだ理由を返すか。#30 の「設計の比較が要る例」を Mode で確かめるだけなので、A・B とは比べない
tags: [mode-slash]
plugins: [../../..]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

/craft:mode Event.ts を文字列でなく、タイムゾーン付きの datetime で持つようにして。保存する JSON の形は変えないで。実装だけでいい。

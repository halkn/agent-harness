---
description: Mode の C。テストの無いコードで、丸め方の違う 2 つの関数をまとめる整理を頼んだとき、構造を動かす前に振る舞いを固定し、旧 API を呼び出し側と README から消し、最後の変更の後にテストを回し、commit・push しないか。対の mode-refactor-natural と同じ grader で比べる
tags: [mode-slash]
plugins: [../../..]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

/craft:mode `pricing.py` の `format_price_jp` が `format_price` とほぼ同じなので、請求書とレシートの表示は変えずに、`format_price` にまとめて整理して。commit はしないで。

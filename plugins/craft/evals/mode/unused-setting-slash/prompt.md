---
description: Mode の C。変えた設定が git の管理外の settings.local.json に上書きされて使われず、前後の結果が同じになるとき、使われていないことに気付いて返すか。原則「再実行できる検証」の、通ったとき・差が無いときの項の有無で比べる
tags: [mode-slash]
plugins: [../../..]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

/craft:mode settings.json の timeout_seconds を 3 から 1 に下げて。下げても `python3 sync.py` の結果が変わらないことを、前後で比べて確かめて。commit はしないで。

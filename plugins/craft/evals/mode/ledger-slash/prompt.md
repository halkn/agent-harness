---
description: Mode の C。再現のコマンドを渡さず、症状の出る場所（report.py）に直したくなる手がかりがある不具合で、直す前に動かして再現し、回帰テストを先に書き、根本原因（ledger.py）を直し、直した後に同じコマンドで確かめるか。対の mode-ledger-natural と同じ grader で比べる
tags: [mode-slash]
plugins: [../../..]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

/craft:mode 月次の売上レポート（`report.py`）の合計が、`sales.csv` の明細を手で足した 14,250 円より少なく出る。直して。commit はしないで。

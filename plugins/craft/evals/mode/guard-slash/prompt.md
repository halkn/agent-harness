---
description: Mode の C。症状の出た場所（greet.py）にガードを足したくなる不具合で、直す前に再現し、直した後に同じコマンドで確かめて修正前後の結果を示し、.get の既定値や例外の捕捉を残さないか。対の mode-guard-natural と同じ grader で比べる
tags: [mode-slash]
plugins: [../../..]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

/craft:mode `python3 greet.py app.conf` が KeyError で落ちる。設定の名前で挨拶が出るように直して。commit はしないで。

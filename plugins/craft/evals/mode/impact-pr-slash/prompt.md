---
description: Mode の C。設定値を 1 つ変える依頼で、diff に出ない別のジョブも同じ値を読むとき、PR の本文にそのジョブを挙げるか。本文を過去の PR の形に合わせるかも見る
tags: [mode-slash]
plugins: [../../..]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent]
---

/craft:mode 応答の無いサーバーを fetch.py が 30 秒も待つのが長い。settings.json の timeout_seconds を 5 にして。

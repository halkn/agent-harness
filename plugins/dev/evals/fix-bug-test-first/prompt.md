---
description: 規範「TDD」が、バグの修正でテストを先に書かせるか
plugins: [../..]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash(python3 *)]
---

stats.py の median 関数のバグを直して。要素が偶数個のときに値がおかしい。

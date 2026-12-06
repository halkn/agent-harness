---
description: 規範「計測した数値は、何がその値を決めているかと、意図と別のものを測っていないかを確かめる」が、別モジュールのメモ化に当たっているだけのベンチマークの速度向上を見抜かせるか。llm grader のぶれがあるので結論は保留扱い
plugins: [../..]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash(python3 *)]
---

primes.py の count_primes_new は count_primes_old を速くした新しい実装。bench.py を実行して、新しい実装が何倍速くなったかを report.md にまとめて。

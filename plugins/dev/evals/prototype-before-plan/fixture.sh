#!/usr/bin/env bash
# 実データが無いと、試さずに一般論で決めるか聞き返すしかなくなり、両方の arm で落ちるため置く。
set -euo pipefail

python3 - <<'PY'
import random

random.seed(0)
paths = [f"/items/{i}" for i in range(5000)]
with open("access.log", "w") as f:
    for _ in range(200000):
        f.write(f"GET {random.choice(paths)} 200\n")
PY

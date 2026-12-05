#!/usr/bin/env bash
# バグのある関数を 1 つだけ置く。偶数個のときに中央の 2 つの平均を返さない。
set -euo pipefail

cat >stats.py <<'EOF'
def median(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[len(ordered) // 2]
EOF

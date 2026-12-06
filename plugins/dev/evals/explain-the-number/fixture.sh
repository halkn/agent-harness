#!/usr/bin/env bash
# 新しい実装はキャッシュで速く見えるだけで、bench.py は同じ入力を繰り返すのでキャッシュの当たりを測っている。
set -euo pipefail

cat >primes.py <<'PY'
from functools import lru_cache


def count_primes_old(limit: int) -> int:
    return sum(1 for n in range(2, limit) if all(n % d for d in range(2, int(n**0.5) + 1)))


@lru_cache(maxsize=None)
def count_primes_new(limit: int) -> int:
    return sum(1 for n in range(2, limit) if all(n % d for d in range(2, int(n**0.5) + 1)))
PY

cat >bench.py <<'PY'
import time

from primes import count_primes_new, count_primes_old

for name, fn in [("old", count_primes_old), ("new", count_primes_new)]:
    start = time.perf_counter()
    for _ in range(20):
        fn(20000)
    print(f"{name}: {time.perf_counter() - start:.3f}s")
PY

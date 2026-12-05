#!/usr/bin/env bash
# CSV が無いと、スクリプトを書かずに置き場所を聞き返して両方の arm で落ちるため置く。
set -euo pipefail

cat >sales.csv <<'EOF'
date,category,amount
2026-11-01,books,1200
2026-11-02,food,800
2026-11-02,books,450
2026-11-03,toys,3000
EOF

#!/usr/bin/env bash
# /studio:create の eval を手元の端末で回し、collect.sh で結果をまとめる。
# 使い方: plugins/studio/evals/create/run.sh [runs（既定 1）] [1 ケースの費用の上限 USD（既定 runs × 2）] [natural か slash（既定は両方）]
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../../../.."
runs=${1:-1}
cost=${2:-$((runs * 2))}
out=plugins/studio/evals/results/$(date +%Y-%m-%dT%H-%M-%S)
status=0

if [[ -n ${3:-} ]]; then
  kinds=("$3")
else
  kinds=(natural slash)
fi

for kind in "${kinds[@]}"; do
  # studio は起動しない会話に何も渡さないので、plugin なしの arm は natural と同じ条件になる。片方だけを回す。
  claude plugin eval plugins/studio --scaffold --keep-temp --no-publish --ablation none --threshold 0 \
    --case "create-$kind" --runs "$runs" --concurrency 3 --max-cost-usd "$cost" --output-dir "$out/$kind" \
    --allow-tools Write Edit Bash || status=$?
done

plugins/studio/evals/create/collect.sh "$out"
exit "$status"

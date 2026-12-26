#!/usr/bin/env bash
# /studio:create の eval を手元の端末で回し、作られた HTML の表示も調べて、grader ごとの通過数を出す。
# 使い方: plugins/studio/evals/create/run.sh [runs（既定 1）] [1 ケースの費用の上限 USD（既定 runs × 2）]
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../../../.."
runs=${1:-1}
cost=${2:-$((runs * 2))}
out=plugins/studio/evals/results/$(date +%Y-%m-%dT%H-%M-%S)
status=0

for kind in natural slash; do
  # studio は起動しない会話に何も渡さないので、plugin なしの arm は natural と同じ条件になる。片方だけを回す。
  claude plugin eval plugins/studio --scaffold --keep-temp --no-publish --ablation none --threshold 0 \
    --case "create-$kind" --runs "$runs" --max-cost-usd "$cost" --output-dir "$out/$kind" \
    --allow-tools Write Edit Bash || status=$?

  result=$out/$kind/aggregate-result.json
  [[ -f $result ]] || continue
  i=0
  while read -r trace; do
    i=$((i + 1))
    # trace は <run>/out/、作業ディレクトリは <run>/home/cwd/ にある。
    html=$(dirname "$(dirname "$trace")")/home/cwd/review.html
    if [[ ! -f $html ]]; then
      echo "$kind-$i: review.html が無い"
      continue
    fi
    cp "$html" "$out/$kind-$i.html"
    code=0
    python3 plugins/studio/skills/create/scripts/check-display.py --shots "$out/shots" "$out/$kind-$i.html" >"$out/$kind-$i.display.txt" 2>&1 || code=$?
    echo "$kind-$i: 表示の検査の終了コード $code（0 はみ出しなし・1 はみ出しあり・3 未確認）"
  done < <(jq -r '.cases[].arms.with[].tracePath' "$result")
done

echo
for result in "$out"/*/aggregate-result.json; do
  [[ -f $result ]] || continue
  # 途中で終わった run と、skill が起動していない run は数えない（README の「判定の基準」）。
  jq -r '.cases[] | .name as $c | .arms.with as $all
    | [$all[] | select(.error == null and all(.graders[]; .name != "design-read" or .passed))] as $runs
    | "\($c)\t除いた run\t\(($all | length) - ($runs | length))/\($all | length)",
      ([$runs[].graders[]] | group_by(.name)[] | "\($c)\t\(.[0].name)\t\(map(select(.passed)) | length)/\(length)")' "$result"
  jq -r '"費用 $\(.costUsd)"' "$result"
done
echo "結果: $out"
exit "$status"

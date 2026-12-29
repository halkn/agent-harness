#!/usr/bin/env bash
# run.sh の結果から、作られた HTML を取り出して表示を調べ、grader ごとの通過数を出す。モデルは呼ばない。
# 使い方: plugins/studio/evals/create/collect.sh plugins/studio/evals/results/<日時>
set -euo pipefail

out=$(cd "$1" && pwd)
cd "$(dirname "${BASH_SOURCE[0]}")/../../../.."

for kind in natural slash; do
  result=$out/$kind/aggregate-result.json
  [[ -f $result ]] || continue
  i=0
  pages=()
  while read -r counted trace; do
    i=$((i + 1))
    # --keep-temp は、子が書いた home/ を <run>/sealed/（mode 000）に封じて残す。取り出す間だけ開ける。
    run=$(dirname "$(dirname "$trace")")
    html=$run/sealed/home/cwd/review.html
    saved=$out/$kind-$i.html
    if [[ ! -f $saved && -d $run/sealed ]]; then
      chmod 700 "$run" "$run/sealed"
      if [[ -f $html && ! -L $html ]]; then
        cp "$html" "$saved"
      fi
      chmod 000 "$run/sealed"
      chmod 500 "$run"
    fi
    if [[ ! -f $saved ]]; then
      echo "$kind-$i: review.html を取り出せない（$run）"
      continue
    fi
    # 数えない run は、見た目の比較にも入れない。
    if [[ $counted == true ]]; then
      pages+=("$saved")
    fi
    code=0
    bash plugins/studio/skills/create/scripts/check-display.sh --shots "$out/shots" "$saved" >"$out/$kind-$i.display.txt" 2>&1 || code=$?
    echo "$kind-$i: 表示の検査の終了コード $code（0 はみ出しなし・1 はみ出しあり・3 未確認）"
  done < <(jq -r '.cases[].arms.with[] | "\(.error == null and all(.graders[]; .name != "design-read" or .passed)) \(.tracePath)"' "$result")
  if ((${#pages[@]} > 0)); then
    pnpm exec node plugins/studio/evals/create/consistency.mjs "create-$kind" "${pages[@]}"
  fi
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

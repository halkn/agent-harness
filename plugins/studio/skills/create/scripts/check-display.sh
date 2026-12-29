#!/usr/bin/env bash
# HTML を 360px・1280px の幅とライト・ダークで開き、横のはみ出しを調べる。測る中身は check-display.js にある。
# 使い方: check-display.sh [--shots <スクリーンショットを置くディレクトリ>] <HTML>
#
# playwright-cli（無ければ Playwright 1.59 以降の `playwright cli`）でブラウザを動かす。
# node を直接呼ばないのは、playwright-cli だけがあって node が PATH に無い端末でも動かすため。
#
# 終了コード: 0 = はみ出しなし / 1 = はみ出しあり / 2 = 引数の誤り / 3 = 未確認（ブラウザを動かせない）
set -euo pipefail

usage() {
  echo "使い方: check-display.sh [--shots <ディレクトリ>] <HTML>" >&2
  exit 2
}

unverified() {
  echo "未確認: 表示を確かめられない: $1" >&2
  exit 3
}

# 60 秒で打ち切る。macOS に timeout コマンドが無いので、終わるのを見て待つ。
run() {
  "$@" >"$tmp/out" 2>"$tmp/err" </dev/null &
  local pid=$! deadline=$((SECONDS + 60))
  while kill -0 "$pid" 2>/dev/null; do
    if ((SECONDS >= deadline)); then
      kill -KILL "$pid" 2>/dev/null || true
      wait "$pid" 2>/dev/null || true
      echo "60 秒で終わらない: $*" >"$tmp/err"
      return 1
    fi
    sleep 0.02
  done
  wait "$pid" && ! grep -q '### Error' "$tmp/out"
}

reason() {
  local text
  text=$(cat "$tmp/err")
  [[ -n $text ]] || text=$(cat "$tmp/out")
  printf '%s' "${text:0:500}"
}

# 任意の中身を、JS の decodeURIComponent で戻せる文字列にする。
encode() {
  od -An -v -tx1 | tr -d ' \n' | sed 's/../%&/g'
}

decode() {
  printf '%b' "${1//%/\\x}"
}

tmp=
cli=()
measured=
# run-code は、Playwright 1.59 では作業ディレクトリの外のファイルを読まない。playwright-cli の出力先に置く。
code=.playwright-cli/studio-$$.js

# 途中のコマンドが落ちたときの 1 を、はみ出しの 1 と取り違えさせない。
finish() {
  local status=$?
  if ((${#cli[@]} > 0)); then
    run "${cli[@]}" close || true
  fi
  rm -rf ${tmp:+"$tmp"} "$code"
  if [[ -z $measured && $status != [23] ]]; then
    echo "未確認: 表示を確かめられない: 検査が途中で止まった（終了コード ${status}）" >&2
    status=3
  fi
  exit "$status"
}
trap finish EXIT

shots=
html=
while (($# > 0)); do
  case $1 in
    --shots)
      (($# > 1)) || usage
      shots=$2
      shift
      ;;
    -*)
      usage
      ;;
    *)
      [[ -z $html ]] || usage
      html=$1
      ;;
  esac
  shift
done
[[ -n $html ]] || usage
if [[ ! -f $html ]]; then
  echo "ファイルが無い: $html" >&2
  exit 2
fi
if [[ -n $shots ]]; then
  mkdir -p "$shots"
  name=$(basename "$html")
  shots=$(CDPATH= cd -- "$shots" && pwd)/${name%.*}
fi

# macOS の mktemp -d は、テンプレートを渡さないと TMPDIR を見ない。
tmp=$(mktemp -d "${TMPDIR:-/tmp}/studio.XXXXXX")

for candidate in "playwright-cli" "playwright cli" "npx --no-install playwright cli"; do
  read -ra command <<<"$candidate"
  if run "${command[@]}" --help; then
    cli=("${command[@]}" "-s=studio-$$")
    break
  fi
done
((${#cli[@]} > 0)) || unverified "playwright-cli も、cli を持つ playwright（1.59 以降）も無い"

run "${cli[@]}" open || unverified "$(reason)"
# playwright-cli の既定は file: を開かせない。制限を外さず、読んだ中身を空のページに渡す。
mkdir -p .playwright-cli
# printf の引数の中で失敗しても止まらず、空のページを測ってしまうので、先に代入する。
content=$(encode <"$html") || unverified "HTML を読めない: $html"
{
  echo 'async page => ('
  cat "$(dirname "${BASH_SOURCE[0]}")/check-display.js"
  printf ')(page, { html: decodeURIComponent("%s"), shots: decodeURIComponent("%s") })\n' \
    "$content" "$(printf '%s' "$shots" | encode)"
} >"$code"
run "${cli[@]}" --raw run-code "--filename=$code" || unverified "$(reason)"

result=$(tr -d '"\n' <"$tmp/out")
[[ $result =~ ^([013])/([^/]*)/([^/]*)$ ]] || unverified "測った結果を読めない: ${result:0:200}"
decode "${BASH_REMATCH[2]}"
decode "${BASH_REMATCH[3]}" >&2
measured=1
exit "${BASH_REMATCH[1]}"

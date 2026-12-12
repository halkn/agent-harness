# HTML にする

SKILL.md の手順 5 で、ユーザーに頼まれたときだけ読む。指摘と該当 diff hunk を 1 枚の自己完結 HTML に並べ、画面で仕分けを決められるようにする。`<skill-dir>` は SKILL.md の手順 5 に書いたこの skill のディレクトリに置き換える。

## 手順

### 1. 作業ディレクトリを決める

以降の中間ファイルをここに置く。

```bash
root=$(git rev-parse --show-toplevel) || exit 1
work_root="$root/.scratch/self-review"
if ! git check-ignore -q "$work_root/"; then
  mkdir -p "$root/.scratch" || exit 1
  if [ ! -e "$root/.scratch/.gitignore" ]; then
    printf '%s\n' '*' >"$root/.scratch/.gitignore" || exit 1
  fi
  if ! git check-ignore -q "$work_root/"; then
    echo ".scratch/ を ignore させられませんでした" >&2
    exit 1
  fi
fi
work="$work_root/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$work"
ls -1d "$work_root"/*/ 2>/dev/null | sort -r | tail -n +11 | while IFS= read -r old; do
  rm -rf "$old"
done
echo "work=$work"
```

置き場は、セッションに scratchpad があっても作業木のルートの中の `.scratch/self-review/` にする。以降の手順は Bash のコマンドに `$work` のパスを書いて読み書きする。sandbox の中で動く Bash のコマンドに作業ディレクトリの外のパス（scratchpad を含む）を書くと、`permissions.blockReadsOutsideWorkingDirectories` を有効にした環境では auto モードでも毎回確認が出る。sandbox の外で動くよう除外したコマンド（`gh` など）に渡す scratchpad の絶対パスは確認にならないが、ここで使うのは sandbox の中で動くコマンドなので当てはまらない。環境変数から組んだパスでも同じなので、`$TMPDIR` や `/tmp` にもしない。

シェル変数は Bash の呼び出しをまたいで残らない。以降の手順の `$work` は、ここで出力した `work=` の絶対パスに置き換えて書く。作業木ごとに `.scratch/` が分かれるので、同じリポジトリの複数 worktree のレポートも混ざらない。

- `.scratch/` が ignore されていなければ、`.scratch/.gitignore` に `*` の 1 行を書いて ignore させる。作業木の中のファイルなので、linked worktree でも作業ディレクトリの外（本体のリポジトリの `.git/info/`）に触れない。`*` は `.gitignore` 自身にも一致するので、これも未追跡のファイルとして出ない
- `.scratch/.gitignore` が既にあれば、上書きせず中身もそのままにする。ignore されたかは `git check-ignore -q` で確かめ、されていなければ `$work` を作らずに止まる。ignore されないまま `diff.patch` を置くと、レビュー対象のソースが commit に混ざり得る
- `.scratch/self-review/` はこの skill の置き場で、今回の分を含めて新しい 10 件だけ残し、それより古いものは消す（`.scratch/` はセッションの終わりに消えず、`diff.patch` にはレビュー対象のソースがそのまま入るため）。`.scratch/` の他のファイルには触れない。手で消してもよい

変数名を `base` にしない。次のステップが diff の基準 ref を `base` に入れるため、衝突すると基準 ref 無しのときの報告がパス文字列になる。

### 2. diff を取る

PR モード: base ブランチ名を調べ、base・PR head の順に fetch してから、ローカルで diff を書き出す。`gh` と `git fetch` は、それぞれ何も前置きせず 1 コマンドだけで実行する。

```bash
gh pr view <number> --json baseRefName --jq .baseRefName
git fetch origin <baseRefName>
git fetch origin pull/<number>/head
```

```bash
git diff "origin/<baseRefName>...FETCH_HEAD" >"$work/diff.patch"
```

`gh pr diff > file` にしないのは、ファイルへのリダイレクトを含む呼び出しを丸ごと sandbox の中で動かす環境があり、そこでは `gh` の通信や認証情報の読取が失敗するため。`FETCH_HEAD` は直前の fetch で上書きされるので、PR head の fetch を最後にする。

ローカルモード（コミット済みと未コミットの両方を含める）:

```bash
default=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null || echo origin/main)
upstream=$(git rev-parse --abbrev-ref '@{upstream}' 2>/dev/null || true)
: >"$work/branch.patch"
for candidate in "$upstream" "$default"; do
  [ -n "$candidate" ] || continue
  git rev-parse --verify --quiet "$candidate" >/dev/null 2>&1 || continue
  git diff "$candidate"...HEAD >"$work/branch.patch"
  [ -s "$work/branch.patch" ] && { base="$candidate"; break; }
done
cat "$work/branch.patch" >"$work/diff.patch"
git diff HEAD >>"$work/diff.patch"
echo "base=${base:-なし（未コミット変更のみ）}"
```

**空かどうかは `git diff "$candidate"...HEAD` だけで判定する。** 連結後のファイルで判定すると、未コミット変更が 1 つでもあれば最初の候補で必ず非空になり、そこで止まってコミット済みのブランチ差分が丸ごと落ちる。

候補を順に試すのは、push 済みのブランチでは `@{upstream}` が HEAD と一致して差分が空になるため。git-flow の順序（commit → push → `self-review`）はまさにその状態なので、既定ブランチへのフォールバックが要る。

**どの候補でも空なら base 無しとして、作業ツリーの差分だけを対象にする。** ここで `HEAD~1` に落とすと、まだコミットしていないブランチ（HEAD が既定ブランチと同じコミット）で無関係な直前のコミットを引き込む。ブランチのコミットが対象に入っていないと分かったときは、base を推測せずユーザーに確認する。

選ばれた base は最後の報告に書く。`/code-review` の対象範囲とずれることがあり、ずれていれば「diff 外」の件数として現れる。

**未追跡ファイルは `git diff` に出ない。** 新規ファイルの指摘を「diff 外」にしないために、レビュー前にコミットしておく（git-flow の手順ではコミット・push の後にレビューするので、通常はこの条件を満たしている）。

### 3. findings.json を書く

`$work/findings.json` に書く。スキーマと書き起こしの規約は [findings-schema.md](findings-schema.md) にある。SKILL.md の手順 3 の仕分けと手順 2 の要件の表を、提示した番号の順のまま移す。SKILL.md の手順 1 で取り込んだ人間のコメントは `category: "human"`、`author` にログイン名を入れる。

`assessment.note` にマージ可否の**根拠**を短く書く。可否そのもの（「マージしてよい」等）は書かない。画面が仕分けから算出し、ユーザーが仕分けを変えれば追随するため、note に結論を書くと食い違う。

### 4. レンダリングして検証する

```bash
python3 <skill-dir>/scripts/render_review.py \
  --findings "$work/findings.json" --diff "$work/diff.patch" --out "$work/index.html"
python3 <skill-dir>/scripts/validate_review.py \
  --html "$work/index.html" --expect-findings <件数>
```

`validate_review.py` が落ちたら HTML をユーザーに渡さず、原因を直してからやり直す。

「diff 外」と報告された指摘は、`line` を head 側の行番号として書けていないか、diff の取り方が対象とずれている。まずそこを疑う。件数が合っていれば、行が本当に diff の外（既存バグの指摘など）なので、そのままでよい。

ブラウザで開くなら `--open` を足すか `open "$work/index.html"` を実行する。**ユーザーに頼まれない限り勝手に開かない。** sandbox が `open` を禁じている環境（macOS で Launch Services が塞がれ `-10822` 等で失敗する）では、`$work` を展開した絶対パスで `open <path>` を提示し、ユーザーに `!` 付きで実行してもらう。

### 5. 報告する

- HTML の絶対パス（`$work` を展開したもの。ユーザーが `!open <path>` で開くときに、どのディレクトリからでも使える）
- 判定と、`fix-now`・`ask` の件数
- 「diff 外」の件数
- 画面で仕分けを決めたら「指示文をコピー」で貼り戻せること

指摘の中身を全部テキストで並べ直さない。SKILL.md の手順 4 で既に出していれば、それを繰り返さない。

## 画面の構成

画面で仕分けを決め、その結果を指示文として Claude に貼り戻すための 1 枚の画面。テキストで提示した表と同じ番号・同じ並びで出す。

- **上部の固定バー:** 判定（「このままはマージしない」「確認待ち」「マージしてよい」）、4 区分の件数、「指示文をコピー」ボタン。判定は画面の仕分けに即座に追随する
- **指摘の表:** 1 行に 1 指摘で、行の中の 4 択で仕分けを変える。行を開くと、その下に summary・failure scenario・該当 hunk が出る
  - 初期値から変えた行には、変えた理由を書く欄が出る（任意）
  - `ask` の行には、確かめたいことと答えの欄が出る
- **要件との対応:** 突合したときだけ、表の下に出る
- **キー操作:** `j`/`k` で行を移り、`1`〜`4` で仕分けを選び、`Enter` で開閉する。入力欄にいる間は効かない（`Esc` で抜ける）

**指示文の形:** 「#1・#4 を直して。#2 は Issue に。#3 は対応しない。」に続けて、変えた仕分け（初期値→変更後と理由）と確認への答えが入る。ユーザーがこれを貼り戻したら、SKILL.md の手順 4 の仕分けへの指示として扱う。変えた仕分けは、報告に残す差分でもある。Clipboard API は secure context でしか使えず、`file://` で開くこの画面ではたいてい無いので、`execCommand('copy')` で書く。それも失敗したら、文を選択した状態で出す。

**画面上の変更は `findings.json` には書き戻らない。** 指示文が正本になる。変更は `localStorage` に残るので、閉じて開き直しても保たれる。保存キーは `disposition` と要件の状態を含むので、作り直せば古い上書きは引き継がれない。「初期値に戻す」ボタンでも消せる（確認への答えは残す）。

## 生成物の性質

出力は外部リソースを一切参照しない単一の HTML で、オフラインでも開ける。`validate_review.py` がこれを検証する。CDN やフォントを足したくなっても入れない（レビュー対象のコードが載る画面なので、外部へのリクエストを発生させない）。

## 開発時のテスト

diff パーサと描画のテストはスクリプトに同梱している。

```bash
python3 <skill-dir>/scripts/render_review.py --selftest
```

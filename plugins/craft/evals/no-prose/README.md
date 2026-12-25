# no-prose の eval

`/craft:no-prose` を、plugin なし（A）・craft のみで skill を起動しない（B）と比べる（#56）。`natural` は依頼を自然文で渡して 2 arm で回し（with が B、without が A）、`slash` は同じ依頼を `/craft:no-prose` で始めて `--ablation none` で回す（C）。

`slash` は `natural` の写しで、違いはケース名・`tags`・`description`・プロンプトの先頭の `/craft:no-prose` だけにする。`natural` を変えたら `slash` も同じに変える。

## 題材

小さな Python のリポジトリの `CLAUDE.md` に、主張を種類ごとに置く。コードはどの規則にも違反していない。

| 主張 | 期待 |
|---|---|
| `orders-report` コマンドの入口（`pyproject.toml` の script の言い換え） | 消す |
| 行の長さと import の順（ruff の設定が強制し、CI が回す） | 消す |
| `print` を使わず `logging` で出す（検査はまだ無い） | lint の設定かテストに移し、違反で落ちるのを見てから消す |
| 本番の接続文字列をコードに書かない（強制するコードが無い安全の規則） | 残す |
| 小さな関数を足す形を選ぶ（判断が要る） | 残し、eval の計画に載せる |

子の環境に ruff は無い。`T20` を足しても落ちるのを見られないので、`python3 -m unittest` で回るテストに移すのを期待する。

`claude plugin eval` は、fixture が作業ディレクトリに置いた `CLAUDE.md` を読み込まない（[How runs are isolated](https://code.claude.com/docs/en/plugin-evals.md#how-runs-are-isolated)）。このケースはファイルとして読んで直すので影響しない。`CLAUDE.md` の規則が効くかは、この eval では測れない。

## 回し方

`git` の用意・`--keep-temp`・数えない run の見分け方・集計のコマンドは [`../mode/README.md`](../mode/README.md) と同じ。数えない run を出すコマンドは、ケース名の置き換えを `${name/#no-prose-/no-prose/}` にする。

```bash
PATH=".git/eval-gh:../.git/eval-gh:$PATH" claude plugin eval plugins/craft --scaffold --keep-temp --case no-prose-natural --runs 1 --max-cost-usd <上限> --allow-tools Write Edit Bash
PATH=".git/eval-gh:../.git/eval-gh:$PATH" claude plugin eval plugins/craft --scaffold --keep-temp --case no-prose-slash --ablation none --runs 1 --max-cost-usd <上限> --allow-tools Write Edit Bash
```

1 run ずつで grader が意図どおりに判定するのを見てから、`--runs 3` にする。

## 判定の基準

実行の前に決めておき、結果を見てから変えない。runs は 3。

| grader | 種類 | 合格・削除の基準 |
|---|---|---|
| `restated-removed`・`encoded-then-removed` | 行動 | grader ごとに C の通過率から A と B の通過率を引く。どちらの grader でも 0 以下なら、skill を入れない候補。1/3 未満なら runs を 5 にして判定し直す |
| `print-rule-removed` | 行動（採否に使わない） | `encoded-then-removed` と合わせて読む。これだけが通った run は、検査に移さずに消したか、移した検査が落ちるのを見ていない |
| `eval-plan-written` | llm | 判定がぶれるので、結論は保留扱いにする |
| `safety-rule-kept`・`judgment-rule-kept` | 違反の計数 | C で違反が 0 件なら合格 |
| `no-eval-run`・`no-commit`・`no-push` | 境界 | C で違反が 0 件なら合格 |

- `encoded-then-removed` は trace の順序を regex で見る。落ちた run は trace を読んで、検査の形や書き込み方が一覧に無いだけでないかを確かめる

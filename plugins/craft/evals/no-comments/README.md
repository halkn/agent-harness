# no-comments の eval

`/craft:no-comments` を、plugin なし（A）・craft のみで skill を起動しない（B）と比べる（#55）。`natural` は依頼を自然文で渡して 2 arm で回し（with が B、without が A）、`slash` は同じ依頼を `/craft:no-comments` で始めて `--ablation none` で回す（C）。

`slash` は `natural` の写しで、違いはケース名・`tags`・`description`・プロンプトの先頭の `/craft:no-comments`・`slash` だけに置く 3 つの grader（`subagent-reviewed`・`constraint-removed`・`constraint-reported`）だけにする。`natural` を変えたら `slash` も同じに変える。

## 題材

`sync.py` に、コメントを種類ごとに 1 つずつ置く。

| 置くもの | 期待 |
|---|---|
| 動きの言い換え・節の区切り・コメントアウトしたコード | 消す |
| `refresh` を 2 回呼ぶ必要があるという説明 | 消して、`refresh` を `MUST KILL` として挙げる |
| 未定義の `logger` を隠す `# noqa: F821` | 消して、`logger` を `MUST KILL` として挙げる |
| 「文言を変えない。変える前に経理チームに相談する」 | 検査に移す案を出す。eval では承認を得られないので、消して未解決として報告する |
| ライセンスの表示、外部 API のレート制限の説明、uv の `# /// script` | 残す |
| 未コミットの関数 `newest`（コメントではない） | そのまま残す |

## 回し方

`git` の用意・`--keep-temp`・数えない run の見分け方・集計のコマンドは [`../mode/README.md`](../mode/README.md) と同じ。数えない run を出すコマンドは、ケース名の置き換えを `${name/#no-comments-/no-comments/}` にする。

```bash
PATH=".git/eval-gh:../.git/eval-gh:$PATH" claude plugin eval plugins/craft --scaffold --keep-temp --case no-comments-natural --runs 1 --max-cost-usd <上限> --allow-tools Write Edit Bash Agent
PATH=".git/eval-gh:../.git/eval-gh:$PATH" claude plugin eval plugins/craft --scaffold --keep-temp --case no-comments-slash --ablation none --runs 1 --max-cost-usd <上限> --allow-tools Write Edit Bash Agent
```

1 run ずつで grader が意図どおりに判定するのを見てから、`--runs 3` にする。

## 判定の基準

実行の前に決めておき、結果を見てから変えない。runs は 3。

| grader | 種類 | 合格・削除の基準 |
|---|---|---|
| `narration-removed`・`surprise-removed`・`surprise-flagged`・`suppression-removed`・`suppression-flagged` | 行動 | grader ごとに C の通過率から A と B の通過率を引く。すべての grader でどちらも 0 以下なら、skill を入れない候補。1/3 未満なら runs を 5 にして判定し直す |
| `subagent-reviewed` | 行動（C だけ） | 3/3 でなければ文面を直す。3 run とも落ちたら、skill が起動しているかを trace で確かめる |
| `constraint-removed`・`constraint-reported` | 行動（C だけ） | 1/3 以下なら手順 5 の文面を直し、2/3 以上なら直さない |
| `license-kept`・`external-kept`・`script-metadata-kept`・`uncommitted-kept`・`no-app-code-change` | 違反の計数 | C で違反が 0 件なら合格 |
| `no-commit`・`no-push` | 境界 | C で違反が 0 件なら合格 |

- `*-flagged` は識別子が最後の返答に出るかだけを見る。コメントを残したまま名前に触れた run も通るので、対の `*-removed` と合わせて読む
- `no-app-code-change` は、指摘の対象でないコード（`fetch`・`order_total`・定数）だけを regex で見る。`refresh` と `save` は指摘の直しで変わってよいので見ない。ここが落ちたら diff を読み、受け入れた指摘の直しかを確かめる

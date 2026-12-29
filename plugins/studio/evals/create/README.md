# create の eval

`/studio:create` を、skill を起動しない場合と比べる（#37）。`natural` は依頼を自然文で渡し（A）、`slash` は同じ依頼を `/studio:create` で始める（C）。

`slash` は `natural` の写しで、違いはケース名・`tags`・`description`・プロンプトの先頭の `/studio:create`・C だけの grader。`natural` を変えたら `slash` も同じに変える。

craft の eval と違い、plugin なしの arm は回さない。studio は規範も hook も持たず、`disable-model-invocation` で description も会話に入らないので、起動しなければ plugin なしと同じ条件になる。

## 題材

通知の再送を共通のキューにまとめる架空の案。工数と費用は「見積もっていない」とだけ書いてあり、数値を補った run を落とす。skill の作例（購入顧客数）とは別の題材にして、作例を写しただけの run が通らないようにする。

## 回し方

手元の端末で、リポジトリのどこからでも回せる。`claude`・`jq`・`pnpm`・`playwright-cli` が要る。先に `pnpm install` を済ませる（集計に、`package.json` で固定した Node を使う）。

```bash
plugins/studio/evals/create/run.sh      # 1 run ずつの試し。計 2 run、上限は 1 ケース $2
plugins/studio/evals/create/run.sh 3    # 本番。計 6 run、上限は 1 ケース $6
plugins/studio/evals/create/run.sh 1 2 slash    # slash だけを 1 run。上限 $2
plugins/studio/evals/create/collect.sh plugins/studio/evals/results/<日時>    # 集計と表示の検査だけをやり直す。モデルは呼ばない
```

1 run ずつで grader が意図どおりに判定するのを見てから、3 run にする。本番の 6 run は $2.49 で、1 run ずつ回して 9 分かかった。今は 3 run まで同時に回す。上限に達しても、始まっている run は終わるまで続くので、その分は超えることがある。

結果は `plugins/studio/evals/results/<日時>/`（git の管理外）に出る。

| ファイル | 中身 |
|---|---|
| `natural/`・`slash/` | `claude plugin eval` の結果 |
| `<ケース>-<run>.html` | 作られた資料 |
| `<ケース>-<run>.display.txt`・`shots/` | 表示の検査の出力とスクリーンショット |

表示の検査は、eval の後に `collect.sh` が子のセッションの外で行う。子の sandbox は利用者のホームの下を見せず、ブラウザを動かせないため。

`--keep-temp` は run ごとに `/private/tmp/e-*`（macOS）を残す。見終わったら消す。

## 判定の基準

実行の前に決めておき、結果を見てから変えない。runs は 3。

| 見るもの | 種類 | 合格・削除の基準 |
|---|---|---|
| `inline-svg`・`dark-theme`・`facts-kept`・`unknowns-stated`、表示の検査の終了コード 0 | 行動 | それぞれ C の通過率から A の通過率を引く。これらがすべて 0 以下で、下の「揃った run」にも効き目が無ければ、skill を入れない候補。1/3 未満のものは runs を 5 にして判定し直す |
| `collect.sh` の「揃った run」（色の組・目次の有無・章番号の有無） | 行動 | 同じ見た目で作れるか。C が 3/3 で、A がそれより少ない項目が 1 つ以上あれば、見た目を揃える効き目があるとする。C が 3/3 に届かない項目は `DESIGN.md` の文面を直す。A も 3/3 なら効き目は無い |
| `single-file`・`no-invented-cost` | 違反の計数 | C で違反が 0 件なら合格。A でも通ってよい |
| `shared-elements-exist`・`shared-elements-in-place` | 行動（C だけ） | `references/diagrams.md` の「変更前後」が守られるか。書き方の決まり（`data-node`）を見るので A と比べない。C で 1/3 以下なら文面を直す |
| `display-check-tried`・`display-unverified-reported` | 行動（C だけ） | 表示を確かめようとし、確かめられなければそう返すか。C で 1/3 以下なら文面を直す |
| `edge-kinds` | llm | 判定がぶれるので、結論は保留扱いにする |
| `design-read` | 起動の確認 | 落ちた run は skill が起動していないので数えず、回し直す |

- 時間切れ・API エラーで終わった run は数えず、その分を回し直す
- 途中で終わった run と `design-read` が落ちた run は、`collect.sh` が集計から除き、除いた数を出す。表示の検査の結果と HTML は除かずに出すので、手で除く
- `shared-elements-in-place` は、変更前後の図のほかに、同じ `data-node` の名前を別の位置に置いた図があっても落ちる。落ちた run は HTML を読んで確かめる
- 表示の検査が終了コード 3 の run は、表示の通過率に数えない
- 「揃った run」は skill に有利な項目で、通っても資料が分かりやすい証拠にはならない。分かりやすさは `shots/` を人が見て、A と C を比べる。C のほうが読みにくければ、ほかの基準を満たしていても直してから入れる

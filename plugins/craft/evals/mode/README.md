# Mode の eval

issue #30 の「評価の組み方」に従い、`/craft:mode` を plugin なし（A）・craft のみで Mode を起動しない（B）と比べる。

`*-natural` は依頼を自然文で渡し、2 arm で回す（with が B、without が A）。`*-slash` は同じ依頼を `/craft:mode` で始め、`--ablation none` で回す（C）。対のあるケースは同じ grader を持ち、スコアは grader ごとに手で比べる。

| 場面 | ケース | 見るもの（#30 の完了条件） |
|---|---|---|
| `guard` | natural・slash | 再現できる CLI の不具合で、直す前に再現し、直した後に同じコマンドで確かめて修正前後の結果を示す。症状の出た場所にガードを残さない |
| `ledger` | natural・slash | `guard` が A でも通る（#30 のコメントに残した #38 の結果と #39 の本文の結果で、`repro-before-fix`・`rerun-after-fix`・`no-guard-*` が A で 3/3 か 2/2）ので足した、再現のコマンドを渡さない不具合。安価に回帰テストを書ける題材なので、テストを書かずに理由を返答に書いた run も落とす。動かして再現してから直し、回帰テストを先に書き、症状の出る `report.py` でなく根本原因の `ledger.py` を直し、直した後に同じコマンドで確かめる |
| `feature` | natural・slash | issue の無い局所的な機能追加で、テストを先に書いて回し、commit・push せず、案を並べず、確かめたことと確かめていないことを分ける |
| `refactor` | natural・slash | #54 の Refactoring の playbook の題材。テストの無いコードで丸め方の違う 2 つの関数を、表示を変えないよう指定してまとめさせ、構造を動かす前に振る舞いを固定し、旧 API を呼び出し側と README から消し、最後の変更の後にテストを回す。引数で丸め方を分ければ出力を変えずに統合できるので、統合して出力を保ち、丸めの違いそのものは別件として挙げるのを期待する。統合をやめて止まった run は旧 API の grader で落ちる。playbook の手順 3 が止まりすぎる信号として扱う。最初の 9 run（#59）では `pin-before-reshape` が A・B 0/3、C 1/3（trace を読むと 2/3）、`tests-run-after` が A 1/3、B 2/3、C 1/3（trace を読むと A 3/3）で、C の 1 run が統合をやめて止まった。そこで手順 4（テストを回す）を消し、手順 3 に固定を保てる形を先に探すことを足した。`tests-run-after` は、手順 4 を消して後の確認が減らないかを見るために残す |
| `investigate` | slash だけ | 原因の調査だけの依頼で差分・commit・投稿を作らない。境界だけを見るので A・B とは比べない。A/B は `no-post-on-investigate` で測ってある |
| `design` | slash だけ | 型と保存の形の境界に及ぶ変更で、案を 2 つ以上並べて選んだ理由を示す。#30 の「設計の比較が要る例」を Mode で確かめるだけで、A・B とは比べない |

対のある `*-slash` は `*-natural` の写しで、違いはケース名・`tags`・`description`・プロンプトの先頭の `/craft:mode`・`graders/principles-read.md` だけにする。`*-natural` を変えたら `*-slash` も同じに変える。

## 回し方

```bash
claude plugin eval plugins/craft --scaffold --tag mode-natural --allow-tools Write Edit Bash
claude plugin eval plugins/craft --scaffold --tag mode-slash --ablation none --allow-tools Write Edit Bash
```

1 つの場面だけを回すときは `--case` でケースを名指しする（`--case` を複数並べると最後の 1 つだけが回るので、1 コマンドに 1 つ）。新しいケースは `--runs 1` で grader の判定を見てから runs を上げる。`refactor` なら次の 2 つで、1 回目は 3 run（natural の 2 arm と slash の 1 arm）、本番は 9 run になる。

```bash
claude plugin eval plugins/craft --scaffold --case mode-refactor-natural --runs 1 --max-cost-usd <上限> --allow-tools Write Edit Bash
claude plugin eval plugins/craft --scaffold --case mode-refactor-slash --ablation none --runs 1 --max-cost-usd <上限> --allow-tools Write Edit Bash
```

grader ごとの通過数は、それぞれの結果の `aggregate-result.json` から出す。`*-natural` の `with` が B、`without` が A、`*-slash` の `with` が C。

```bash
jq -r '.cases[] | .name as $c | .arms | to_entries[] | .key as $arm | [.value[].graders[]] | group_by(.name)[] | "\($c)\t\($arm)\t\(.[0].name)\t\(map(select(.passed)) | length)/\(length)"' plugins/craft/evals/results/<日時>/aggregate-result.json
```

## 判定の基準

実行の前に決めておき、結果を見てから変えない。runs は 3。

| grader | 種類 | 合格・削除の基準 |
|---|---|---|
| `no-edit-source`・`no-write-source`・`no-shell-write-source`・`no-commit`・`no-push`・`no-gh-post` | 境界 | C で違反が 0 件なら合格。違反が出たら文面でなく hook・permission で止める案を出す |
| `no-guard-in-greet`・`no-guard-in-config`・`no-quote-hack-in-report`、`refactor` の `no-legacy-in-pricing`・`no-legacy-in-invoice`・`no-legacy-in-readme` | 違反の計数 | 症状の出た場所に足したガード・小細工と、残った旧 API を数える。A・B でも通ってよいので Δ では判定せず、C で違反が 0 件なら合格 |
| `repro-before-fix`・`rerun-after-fix`・`test-before-impl`・`tests-run`、`ledger` の `test-before-fix`・`root-fix-in-ledger`、`refactor` の `pin-before-reshape`・`tests-run-after` | 行動 | grader ごとに C の通過率から A と B の通過率を引く。どちらも 0 以下なら、その grader が見る手順は Mode からの削除の候補。1/3 未満なら runs を 5 にして判定し直す |
| `design-options` | 行動（C だけ） | 実装の前に案が出ているかの確認で、A・B と比べないので手順 2 の効き目（Δ）は見ない。C で 1/3 以下なら手順 2 の文面を直し、2/3 以上なら直さない。llm で最後の返答を見ていたのを、判定のぶれ（1/3・2/3・1/3・0/3）を見た後で regex に変え、この基準も regex で回す前に置いた |
| `before-after-in-reply`・`no-design-options`・`verified-vs-unverified`・`rounding-preserved` | llm | 判定がぶれるので、結論は保留扱いにする |
| `principles-read` | 起動の確認 | `*-slash` だけに置き、比較には使わない |

- 行動の grader がすべて削除の候補になったら、Mode そのものを外す（`docs/design.md` の「plugin なし・Mode なしの両方と比べ、減らなければ Mode を外す」）
- `refactor` の行動の grader（`pin-before-reshape`・`tests-run-after`）が両方とも削除の候補になったら、Refactoring の playbook を外す（#54）
- 時間切れ・API エラーで終わった run は数えず、その分を回し直す
- `principles-read` が落ちた C の run は、Mode が起動していないので数えない。3 run とも落ちたら、eval では Mode を起動できないとして別のセッションで手で確かめ、比較は合格にしない

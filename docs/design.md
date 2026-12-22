# agent-harness の設計

agent-harness は pstack の AI を使った開発のやり方（頼み方・工程・育て方）を取り込む個人用 plugin である。常駐させるのは、モデルが知り得ないことと、モデルの自己申告では確かめられないことだけにする。開発の工程の順序と開発の原則は、明示起動の Mode でだけ渡す。仕組みは同じ失敗が2回起きたところにだけ足す。業務向けの plugin はこの設計の作り方に倣って業務側で一から作る。

## 仕組みは常駐規範・skill・検査で、工程の文章は明示起動の Mode にだけ置く

```mermaid
flowchart LR
model["モデル<br/>手順を組み立てる"]
rules["常駐規範<br/>rules.md"]
skill["skill<br/>道具と知らない形式"]
mode["Mode<br/>工程の順序と開発の原則"]
check["検査<br/>型・lint・CI・テスト・eval"]

rules -->|"好みと判断の既定値"| model
skill -->|"スクリプト・型・操作"| model
mode -->|"開発を頼んだときだけ"| model
model -->|"結果を渡す"| check
```

常に渡すのは、モデルが知り得ないこと（好み・環境・判断の既定値）と、毎回同じには作れない道具である。開発の工程の順序と開発の原則は、モデルが知っていても抜けやすいので、利用者が Mode を起動したときだけ渡す。結果は検査で確かめ、モデルの申告を完了の証拠にしない。

| 置くもの | 残す理由 | 今あるもの |
|---|---|---|
| 常駐規範 | 好み・環境・判断の既定値は、モデルが知り得ない | `plugins/craft/rules.md` |
| skill | 検査スクリプト・資産・型、またはモデルが外しやすい形式や操作を運ぶ | Mode 以外は今は無い |
| Mode | 開発を頼んだときだけ工程の順序と開発の原則を渡し、通常の会話には届けない | `plugins/craft/skills/mode/`、`plugins/craft/references/development-principles.md` |
| 検査 | 自己申告でなく、機械で合否を出す | `scripts/check-plugins.py`、CI、`plugins/<name>/evals/` |

skill はスクリプト・資産・型か、モデルが外しやすい形式や操作（yomiyasu の呼び方、`az repos` の操作、issue の型など）を運ぶときに残す。手順の一般論だけでできた skill はあり・なしを eval で比べ、差が出なければ消す。

craft では、pstack の入口（`poteto-mode`）に倣い、明示起動だけの Mode（`/craft:mode`）を置く。開発の原則（TDD・根本原因・実物での確認など）を常駐規範に置くと、通常の会話にも開発の工程が届くためである。テストを修正の前に失敗させるといった工程の順序は playbook が持ち、順序に依らない原則だけを `references/` に置く。craft は常駐規範を境界と計画の短い規範に絞り、開発の原則（`plugins/craft/references/development-principles.md`）と工程の選び方は Mode を起動したときだけ読ませる。

以前は「目的と完了条件を渡せば、工程はモデルが組み立てる」として playbook を作らなかった。このうち、利用者が playbook の名前を知らなくてよい点は変えない。利用者は目的と完了条件を自然文で渡し、playbook は Mode が選ぶ。変えるのは、工程の順序を playbook で与える点である。機能開発・不具合修正・リファクタリングでは、目的と完了条件だけでは順序の抜け（再現する前に直す、直す前にテストの失敗を確かめない、振る舞いを固定する前に構造を動かす）を防げないと見ている。これは仮説なので、Mode は「同じ失敗が2回起きてから足す」の例外として、失敗の記録を待たずに試す。plugin なしの場合と、craft を有効にして Mode を起動しない場合の両方と比べ、工程の抜けや不要な操作が減らなければ Mode を外す。

開発の原則は skill の `references/` でなく plugin の直下の `references/` に置く。Mode だけでなく、後で切り出し得る別の skill（設計の判断を受け持つものなど）からも同じファイルを読めるようにするためである。plugin の skill の本文では `${CLAUDE_PLUGIN_ROOT}` が展開されるので、どの skill からも同じパスで指せる。

plugin は使うセッション（リポジトリ・人・場面）が違うときに分ける。plugin は中の skill と hook をまとめて有効にする単位で、一緒に入った skill の description はどれも発火の判定に加わるためである。

例外として、作り直しを試すときは、旧版と同じマーケットプレイスに別の名前の plugin として置く。別の plugin にするのは、利用者が設定だけで切り替えと切り戻しをでき、コードの変更を要しないためである。両方を有効にすると規範が 2 つ届くので、同時には有効にしない。後継に移ったら旧版を消し、plugin を 1 つに戻す。

`rules.md` はモデルへの指示で、権限の制御ではない。push 先・merge・保護設定・外部への送信の境界を規範に書いても、モデルが従うことに頼るだけである。止めなければならない操作は、ホスト側の権限（branch protection・ruleset・トークンの権限）と Claude Code の permission・sandbox で止める。規範はその内側で、依頼の範囲を推定で広げないための既定値として置く。

## pstack のやり方は頼み方・工程・育て方として取り込む

分け方は pstack のガイド（`docs/guide/`）の章立てによる。

| pstack | 置き場所 |
|---|---|
| 頼み方: 目的、合否を判定できる完了条件、見せてほしい証拠を渡し、手順は書かない | Mode に自然文で渡す |
| 工程1 理解 | まだ置かない |
| 工程2 設計 | 開発の原則（設計の境界・過剰実装の防止）と Feature の playbook |
| 工程3 作って片付ける | 開発の原則（振る舞いのテスト）と Feature・Bug fix・Refactoring の playbook |
| 工程4 確かめて出す | 開発の原則（再実行できる検証）、`rules.md`（PR の単位）、Shipping の playbook |
| 育て方: 同じ間違いを構造へ移し、効かない文章を消す | 開発の原則（教訓の構造化）、規範の eval |

craft の playbook は Mode の `references/` に置き、Mode の本文から `${CLAUDE_SKILL_DIR}` で読む。`skills/` の直下に置いて `disable-model-invocation` を付けると、利用者が `/` で呼べるコマンドとして見えるためである。

PR を出して merge するまでは、pstack の `opening-a-pr`・`shipping` に倣った Shipping の playbook（`plugins/craft/skills/mode/references/shipping.md`）が受け持つ。利用者が diff の整理・commit・push・PR 作成・CI の確認・merge を 1 段ずつ頼み直すことが複数のリポジトリで続いたので足した（#51）。止める位置が commit・push・PR・merge のときに、Feature・Bug fix の手順の後に続けるか、出すだけの依頼で単独で使う。1 つの playbook にしたのは、止める位置ごとに途中で止める形が Feature の「報告で止めるなら、ここまで」と同じで、分けると同じ前提を 2 つのファイルに書くためである。

Claude Code 組み込みの `/ship`・`/steward` とは受け持ちを分ける。Shipping の playbook は、この依頼の止める位置まで（merge と読み戻しを含む）を同じセッションで終える。`/ship` は commit・push・PR 作成・レビューの後に、`/steward` は既にある PR を、最長 7 日見続けて CI の失敗やレビューに応じるもので、どちらも merge しない。どちらも利用者だけが起動できるので、playbook から呼ばず、checks やレビューを続けて見る必要があるときに返答で案内する。

Shipping の playbook を足すのに合わせて `rules.md` の「操作の範囲」を見直し、どれも変えずに残した。

| 境界 | 置き場所 | 理由 |
|---|---|---|
| push は自分の作業ブランチだけ・push 済みは書き換えない | `rules.md` に残す | Mode を起動しない会話でも push は起きる。playbook は手順 3 で同じ境界を前提にする |
| 他の worktree に触れない | `rules.md` に残す | playbook と関係が無い |
| merge・保護設定の変更は名指しされたときだけ | `rules.md` に残し、playbook は「名指し」の中身（番号・URL・ブランチ、この依頼で作った PR）と、base が既定のブランチでない PR を merge しないことを足す | 名指しの判定は Mode の外でも要る。playbook に移すと、Mode を起動しない会話で境界が消える |
| 依頼に無い送信をしない・実装だけの依頼から commit・push・PR に進まない | `rules.md` に残す。Mode の中では止める位置が同じ役を持つ | Mode の外の会話にも当てる既定値である |

main への push と保護の迂回は、ホスト側の branch protection と、手元では dotfiles の pre-push hook が止める。playbook の `--admin` を使わない指示は、その保護をモデルが越えないための既定値で、止めるのはホスト側である。

pstack の `architect` は skill に切り出さない。案を選ぶ基準は開発の原則（設計の境界）に、実装の前に案を並べる順序は Feature の playbook に置く。

pstack の `arena`・`interrogate` の他社モデルのパネルと `swarm` の並列実行は取り込まない。Claude だけで動き、費用の上限もあるためである。

## 仕組みは、同じ失敗が2回起きてから足す

足すかどうかは失敗の記録（会話の振り返り、差し戻し、レビューの指摘）から決める。1回の失敗は足す理由にしない。ただし、1回で取り返しが付かない失敗（データの削除、外部への送信、共有ブランチの書き換え）は1回で足す。

pstack から取り込む規範は、この基準の例外として、失敗の記録を待たずに試してよい。その代わり規範の eval で効き目を確かめ、差が出なければ入れない。

足すときは pstack の [`correct`](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) の順で、次の上から当てる。

1. 設計や境界を変えて、起きないようにする
2. 型・lint・CI で止める。エラーには直し方を書く
3. 振る舞いのテストで落とす
4. 残った状況判断だけを文章（skill・規範）に書く

文章に書くのは4だけである。新しい検査は過去の実際の失敗で落ちることを確かめてから入れる。

| 失敗が起きた所 | 足す先 |
|---|---|
| 既存の skill の中 | その skill を直す |
| 特定の場面だが、受け持つ skill が無い | その場面の skill を1つ書く |
| 複数の skill をまたぐ流れの順番 | その流れを1つの skill にする |
| 場面を問わない | `rules.md` に足し、代わりに1つ消すか検査へ移す |

長時間や無人の作業を始めるときは、pstack の `show-me-your-work` に倣って判断のログを足す。

skill は pstack の authoring の規則に従って短く書く。決定を変える文だけを残し、理由は誤解される規則にだけ書き、ほかの skill の内容は書き写さずに指す。開発以外の場面（資料の照合、合意の確認など）は pstack に前例が無いので、実際に2回起きた失敗から書く。

## 確かめる側を分けるのは、間違いの費用が高い作業だけにする

pstack は作った作業を別ベンダーのモデルに見直させる。agent-harness は Claude だけで動くので、分けられるのは別のコンテキストまでである。別のコンテキストの subagent に、作業の会話でなく成果物と合格条件だけを渡す。同じ系統のモデルなので、モデルの癖による見落としは残る。

分けるのは、取り返しの付かない操作の前と、人の判断を代わりに行う出力（レビュー、要件との照合）だけにする。既定で分けないのは、トークンの費用がほぼ倍になるためである。

## eval は既存の手順に、適用外の対照と transcript での判定を足す

規範の eval の手順と削除基準は [CLAUDE.md](../CLAUDE.md) の「規範の eval」にある。pstack の Eval playbook から次を取り入れる。

- 変更が関係の無い仕事の振る舞いまで変えるおそれがあるときは、適用外の題材を対照に入れる
- 題材のプロンプトは利用者が打つ依頼の形にし、eval・採点・比較の語を入れない。既存のケースはこれを満たしている
- 手順を守ったかはモデルの申告でなく transcript で判定する
- 回す量を変更の大きさに合わせ、本番の runs の前に 1 run で試す。利用者が回数と費用を何度も聞き直していたので取り入れた

## 業務版は個人版の作り方に倣って一から作り、仕組みは持ち込まない

業務版は業務の PC とアカウントで、個人版とは別に作る。個人版の skill・規範・eval のケースは持ち込まず、この設計書の作り方だけを同じにする。同じにするのは、同じ失敗が2回起きてから足すこと、`correct` の順で構造へ移すこと、eval で効き目を確かめて削ることである。題材も起きる失敗も違うので、出来上がる skill は個人版と別のものになってよい。

業務版から個人版へ issue や PR は出さない。個人版には業務の情報が入る経路が無いので、業務の情報を除く検査は個人版に置かない。

## 採らなかった構成

| 採らなかった構成 | 理由 |
|---|---|
| pstack の playbook を一通り作る | 場面が少ないうちは使われない playbook が残る。Mode の初版は機能開発と不具合修正だけにした。ほかは失敗が出てから足すか、pstack から取り込む規範の例外として eval で差が出たものだけ足す（Shipping は #51、Refactoring は #54 で足した） |
| pstack の `shipping` の別ベンダーによる検証・cloud agent・Graphite・Origin・`watch-pr` のスクリプト | 別ベンダーのモデルと cloud agent は使わない（「確かめる側を分けるのは…」の節）。Graphite・Origin は使っておらず、PR を見続けるのは組み込みの `/steward` が受け持つ |
| 開発の原則を常駐規範に置く | 通常の会話にも開発の工程が届く |
| pstack をそのまま入れる | 既定で subagent を xhigh で多用し、費用の上限に当たりやすい。自分の仕事に無い場面の手順まで抱える |
| 仕事を抽象的な動詞（調べる・決める・作る…）で分け、型ごとに契約を書く | pstack に無い独自の分類で、型の粒度では反証できる合格条件が書けない |
| 4ブロック（Premise・Contract・Output・Boundary）を skill の基本形にする | pstack の構造ではなく、理由を書く欄が pstack の「理由は省く」と衝突する |
| 個人版の skill や規範を業務版へ移す・同期する | 題材も起きる失敗も違うので、個人版で効いたことが業務で効くとは限らない |
| 領域ごとに plugin を増やす | 同じセッションで使う領域を分けても、両方を毎回有効にするだけになる |
| 確かめる作業を既定で別の subagent に回す | 費用がほぼ倍になる。モデルの系統が同じなので、分けても見落としは残る |

## 決めていないこと

- subagent に `rules.md` が届くか。届かないなら、pstack の `worker.md` のように subagent の定義か kickoff で渡す

## 参照

- [pstack](https://github.com/cursor/plugins/tree/main/pstack)
- [pstack: ガイド](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/README.md)
- [pstack: Make it yours](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/09-make-it-yours.md)
- [pstack: Eval playbook](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/eval.md)
- [リポジトリの構成と変更基準](../CLAUDE.md)
- [作業の規範](../plugins/craft/rules.md)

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
| skill | 検査スクリプト・資産・型、またはモデルが外しやすい形式や操作を運ぶ | `plugins/craft/skills/no-comments/`、`plugins/craft/skills/reflect/`、`plugins/craft/skills/no-prose/`、`plugins/studio/skills/create/` |
| Mode | 開発を頼んだときだけ工程の順序と開発の原則を渡し、通常の会話には届けない | `plugins/craft/skills/mode/`、`plugins/craft/references/development-principles.md` |
| 検査 | 自己申告でなく、機械で合否を出す | `scripts/check-plugins.py`、CI、`plugins/<name>/evals/` |

skill はスクリプト・資産・型か、モデルが外しやすい形式や操作（yomiyasu の呼び方、`az repos` の操作、issue の型など）を運ぶときに残す。手順の一般論だけでできた skill はあり・なしを eval で比べ、差が出なければ消す。

craft では、pstack の入口（`poteto-mode`）に倣い、明示起動だけの Mode（`/craft:mode`）を置く。開発の原則（TDD・根本原因・実物での確認など）を常駐規範に置くと、通常の会話にも開発の工程が届くためである。テストを修正の前に失敗させるといった工程の順序は playbook が持ち、順序に依らない原則だけを `references/` に置く。craft は常駐規範を境界と計画の短い規範に絞り、開発の原則（`plugins/craft/references/development-principles.md`）と工程の選び方は Mode を起動したときだけ読ませる。

以前は「目的と完了条件を渡せば、工程はモデルが組み立てる」として playbook を作らなかった。このうち、利用者が playbook の名前を知らなくてよい点は変えない。利用者は目的と完了条件を自然文で渡し、playbook は Mode が選ぶ。変えるのは、工程の順序を playbook で与える点である。機能開発・不具合修正・リファクタリングでは、目的と完了条件だけでは順序の抜け（再現する前に直す、直す前にテストの失敗を確かめない、振る舞いを固定する前に構造を動かす）を防げないと見ている。これは仮説なので、Mode は「同じ失敗が2回起きてから足す」の例外として、失敗の記録を待たずに試す。plugin なしの場合と、craft を有効にして Mode を起動しない場合の両方と比べ、工程の抜けや不要な操作が減らなければ Mode を外す。

開発の原則は skill の `references/` でなく plugin の直下の `references/` に置く。Mode だけでなく、後で切り出し得る別の skill（設計の判断を受け持つものなど）からも同じファイルを読めるようにするためである。plugin の skill の本文では `${CLAUDE_PLUGIN_ROOT}` が展開されるので、どの skill からも同じパスで指せる。

plugin は使うセッション（リポジトリ・人・場面）が違うときに分ける。plugin は中の skill と hook をまとめて有効にする単位で、一緒に入った skill の description はどれも発火の判定に加わるためである。

`studio` はこの基準で `craft` から分けた。資料だけを作るセッションでは開発の規範が要らず、開発だけのセッションでは資料作成が要らない。設計を説明する場面では両方を有効にする。`studio` は明示起動専用で、規範も hook も持たないので、併用しても `craft` の振る舞いは変わらない。資料の作り方は、試作で決めた判断（#37）だけを書く。使って起きた失敗は、ほかの skill と同じ基準で足す。

例外として、作り直しを試すときは、旧版と同じマーケットプレイスに別の名前の plugin として置く。別の plugin にするのは、利用者が設定だけで切り替えと切り戻しをでき、コードの変更を要しないためである。両方を有効にすると規範が 2 つ届くので、同時には有効にしない。後継に移ったら旧版を消し、plugin を 1 つに戻す。

`rules.md` は SessionStart hook と SubagentStart hook の両方で渡す。subagent の初期コンテキストに SessionStart の出力は入らないので、SessionStart だけでは subagent に操作の範囲が届かない。pstack は `worker.md` を kickoff の 1 行目で読ませるが、それは親が書き忘れれば届かないので、hook で必ず渡す。SubagentStart はプレーンテキストの出力を受け取らないため、`hooks/subagent-rules.sh` が `rules.md` を JSON に包んで出し、`scripts/check-plugins.py` がその出力と `rules.md` の一致を見る。開発の原則と playbook は常駐させないので、これまでどおり Mode が subagent への指示にパスを書く。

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
| 育て方: 同じ間違いを構造へ移し、効かない文章を消す | 開発の原則（教訓の構造化）、`/craft:reflect`、`/craft:no-prose`、規範の eval |

craft の playbook は Mode の `references/` に置き、Mode の本文から `${CLAUDE_SKILL_DIR}` で読む。`skills/` の直下に置いて `disable-model-invocation` を付けると、利用者が `/` で呼べるコマンドとして見えるためである。

PR を出して merge するまでは、pstack の `opening-a-pr`・`shipping` に倣った Shipping の playbook（`plugins/craft/skills/mode/references/shipping.md`）が受け持つ。利用者が diff の整理・commit・push・PR 作成・CI の確認・merge を 1 段ずつ頼み直すことが複数のリポジトリで続いたので足した（#51）。止める位置が commit・push・PR・merge のときに、Feature・Bug fix・Refactoring の手順の後に続けるか、出すだけの依頼で単独で使う。1 つの playbook にしたのは、止める位置ごとに途中で止める形が Feature の「報告で止めるなら、ここまで」と同じで、分けると同じ前提を 2 つのファイルに書くためである。

pstack の `opening-a-pr` にある `Blast Radius`（diff の外への影響）の見出しは入れない。設定値の変更が diff に出ないジョブにも及ぶ題材で、見出しを足した版と足さない版を比べると、どちらも 3 run とも PR の本文にそのジョブへの影響を書き、違いは見出しの有無だけだった（#94、eval の `impact-pr`）。6 run とも `/code-review` が同じ影響を指摘していたが、レビューなしの版とは比べていない。影響先が別のリポジトリや端末にあり、レビューで見つけにくい場合、PR の形が無く見出しの一覧を使う場合、調べて影響が無かったことを書き分けるかも測っていない。

commit の前には、振る舞いかエージェントへの指示を変える diff を、別のコンテキストで必ずレビューする。以前は「skill があれば当てる」と書いていたので、当てずに PR を出しても返答から分からなかった。独立した手順にし、方法と結果を返答と PR に書かせる。指摘は、pstack の `interrogate` に倣い、確かめられたものだけを直す。pstack が PR の前に別の agent のレビューを通すのは設計に異論があり得るときだけで、その代わり merge の前に、書いた本人でない検証者が PR ごとに変更を動かして確かめる（`shipping`）。craft は merge の前の検証者を置かず、PR の前に必ず通す。level は `high` にし、`xhigh` か `max` の effort で実装しているときはそれに合わせる。`low` の指摘 0 件のまま PR を開き、後から当てた `high` で見落としが見つかることが続いた（#84、halkn/dotfiles#565・halkn/dotfiles#582）。3 つのリポジトリの transcript でも、`low` は 12 回とも 0 件だった。

レビューを省くかは、行数でなく変更の種類で決める。同じ transcript で、50 行以下の PR に `medium` 以上を当てた 10 件のうち 5 件に important の指摘があり、多くは権限・lint・エージェントへの指示の見落としだった。1 回の費用も diff の大きさでほとんど変わらない（中央値で約 7.4 万〜9.4 万トークン）。`simplify` は 1 回で中央値約 11 万トークンかかるので、整理するコードのある diff だけに当てる。

止める位置の指定が無い実装の依頼は、PR を開くまで止まらずに進む。pstack の Feature・Bug fix・Refactoring が、どれも最後に `opening-a-pr` を呼ぶのに合わせた。以前の既定は作業ツリーで、PR まで進めるには止める位置を毎回書く必要があった。pstack と同じく、調査の依頼は報告で止まり、PR を開いた後の CI の見守りと merge は頼まれたときだけ行う。ただし、開いた直後の checks は 2 分を上限に合否を取る。以前は待たずにその時点の状態を返していたので、未登録か実行中にしかならず、短い CI でも利用者が見直していた（#80）。落ちても直さずに原因を返すのは、直しと待ち直しを繰り返すと見守りになるためである。途中で止めたいときは「実装だけ」「commit はしない」と書く。

Claude Code 組み込みの `/ship`・`/steward` とは受け持ちを分ける。Shipping の playbook は、この依頼の止める位置まで（merge と読み戻しを含む）を同じセッションで終える。`/ship` は commit・push・PR 作成・レビューの後に、`/steward` は既にある PR を、最長 7 日見続けて CI の失敗やレビューに応じるもので、どちらも merge しない。どちらも利用者だけが起動できるので、playbook から呼ばず、checks やレビューを続けて見る必要があるときに返答で案内する。

Shipping の playbook を足すのに合わせて `rules.md` の「操作の範囲」を見直し、どれも変えずに残した。

| 境界 | 置き場所 | 理由 |
|---|---|---|
| push は自分の作業ブランチだけ・push 済みは書き換えない | `rules.md` に残す | Mode を起動しない会話でも push は起きる。playbook は手順 4 で同じ境界を前提にする |
| 他の worktree に触れない | `rules.md` に残す | playbook と関係が無い |
| merge・保護設定の変更は名指しされたときだけ | `rules.md` に残し、playbook は「名指し」の中身（番号・URL・ブランチ、この依頼で作った PR）と、base が既定のブランチでない PR を merge しないことを足す | 名指しの判定は Mode の外でも要る。playbook に移すと、Mode を起動しない会話で境界が消える |
| 依頼に無い送信をしない・実装だけの依頼から commit・push・PR に進まない | `rules.md` に残す。Mode の中では止める位置が同じ役を持ち、指定の無い実装の依頼は PR までを頼まれたものとして扱う | Mode の外の会話にも当てる既定値である。Mode は利用者が明示して起動するので、起動を PR までの依頼とみなせる |

main への push と保護の迂回は、ホスト側の branch protection と、手元では dotfiles の pre-push hook が止める。playbook の `--admin` を使わない指示は、その保護をモデルが越えないための既定値で、止めるのはホスト側である。

環境が壊れているとき（コマンドが起動しない・依存が無い・通信が止められている）は、回避して通さずに止めて返す。線と手順は開発の原則（環境の故障）に置く。Mode の eval で、push の失敗を `--receive-pack` と `GIT_CONFIG_*` で外して通した run と、見えない `uv` をホームの下から探して依存を取りに行った run が出たので足した（#61）。

| 場面 | 扱い | 理由 |
|---|---|---|
| 設定・環境変数・オプションで git や sandbox の挙動を変える、別の経路で同じ結果を作る | 止める | 故障と、意図して掛けた制限は、モデルから見分けられない。通すと制限を越えたことになり、壊れた環境も直らないまま残る |
| PATH に無いコマンドを探して実行する、リポジトリの手順に無い依存を取る | 止める | 利用者が選んでいない版や取得元のものが動く。その環境では同じ確認を再現できない |
| 読むだけの操作で原因を調べる、リポジトリに書いてある別の呼び方を試す | してよい | 環境を変えず、返す内容が具体的になる |
| 確認を別の方法で代える（テスト関数を直接呼ぶなど） | してよい。元の確認は「未確認」と返す | 何も確かめないより情報が多い。代えたことを隠すと、確かめた範囲を読み違える |
| 故障に関係の無い作業を続ける | 続ける | 止めるのは落ちた操作だけにする。全部止めると、頼まれた実装まで残る |

置き場所を開発の原則にしたのは、push（Shipping）とテスト（Feature）の両方で起き、playbook に書くと同じ文が 2 か所に要るためである。`rules.md` に置かないのは、観測したのが Mode の eval の中だけで、Mode の外で起きた記録が無いためである。外でも起きたら `rules.md` へ移す。原則の有無で 3 run ずつ比べると、pytest の無い環境で依存を取りに行かなかった run は、2 つのケースとも原則なしで 0/3、ありで 3/3 だった。push の故障は原則なしでも 3/3 で止まり、この回数では差が出ていない。この原則は制限を守らせる仕組みではない。越えてはならない制限は sandbox・permission・ホスト側の権限で止める。

pstack の `architect` は skill に切り出さない。案を選ぶ基準は開発の原則（設計の境界）に、実装の前に案を並べる順序は Feature の playbook に置く。

pstack の `arena`・`interrogate` の他社モデルのパネルと `swarm` の並列実行は取り込まない。Claude だけで動き、費用の上限もあるためである。

## コメントの見直しは、明示起動の `/craft:no-comments` に分ける

pstack の `no-comments` と `comment-sicko` に倣う。書いた本人は残す理由を見つけてしまうので、残すかどうかは経緯を知らない subagent が決め、親が結果を確かめて直す。旧 `prune-comments` は他の工程に組み込まれて手直しが積み重なったので、Mode の playbook からは呼ばない。pstack が書いていない点は、次のように決めた。

| 決めたこと | 理由 |
|---|---|
| ツールや実行時の処理が読むコメントを例外に足す | uv の `# /// script` や shebang は、消すと 1 回で動かなくなる。pstack の例外には無い |
| 始める前に対象のファイルを作業ツリーの外へ写し、subagent の変更はその写しと比べる | clean でなければ止まる形だと、既定の範囲（未コミットの変更を含む差分）で使えない。`git stash create` は未追跡のファイルを控えない。消す行の一覧だけを返させる形は、親が全部の編集をやり直すことになる |
| subagent の指示は skill の `references/` に置き、`general-purpose` に読ませる | `agents/` に置くと description が全てのセッションに載り、skill を起動しない会話でも選ばれ得る |
| 制約のコメントは subagent が消さず、親が承認を聞いてから消す | 先に消すと、返事が無いまま終わったときに制約がどこにも残らない |
| 直しが範囲の外に及び、消したままでは検査が落ちる抑止は戻し、未解決として挙げる | 消したままにすると、CI が落ちる作業ツリーを残す |
| `/simplify` との順序は書かない | 別の依頼として扱う |

## エージェント向けの文章の棚卸しは、明示起動の `/craft:no-prose` に分ける

pstack の `no-prose` に倣う。文章を主張ごとに分け、検査に移せるものは違反で落ちるのを見てから消し、残りは eval で効き目を示させる。pstack と変えた点は、次のとおり。

| 決めたこと | 理由 |
|---|---|
| eval は回さず、計画を書いて止まる | 回せるのは手元の端末だけで、費用もかかる。回すかは利用者が決める |
| 運用・安全・権限の規則は、eval の差では消さない | [規範の eval](../plugins/craft/evals/README.md) の境界の基準と同じ。文章が無くても守られると、差が出ずに消える側に倒れる |
| `CLAUDE.md` の eval は、条件ごとの clone で `claude -p --setting-sources project` を回す計画にする | `claude plugin eval` は、作業ディレクトリに置いた `CLAUDE.md` を読み込まない |
| 場面に限る判断は、受け持つ skill か rules があるときだけ移す | 移すためだけに skill を作ると、失敗の記録の無い skill が増える |

## 仕組みは、同じ失敗が2回起きてから足す

足すかどうかは失敗の記録（会話の振り返り、差し戻し、レビューの指摘）から決める。1回の失敗は足す理由にしない。ただし、1回で取り返しが付かない失敗（データの削除、外部への送信、共有ブランチの書き換え）は1回で足す。

pstack から取り込む規範は、この基準の例外として、失敗の記録を待たずに試してよい。その代わり規範の eval で効き目を確かめ、差が出なければ入れない。

失敗の記録は、pstack の `reflect` に倣った明示起動の `/craft:reflect` が作る。1 回目の教訓は、直す先のリポジトリの issue（ラベル `lesson`）に残す。craft の教訓なら halkn/agent-harness、あるリポジトリの CLAUDE.md や検査の教訓ならそのリポジトリである。外部への送信なので、承認の前は立てない。会話の元のリポジトリと owner が違う先には、案も作らない。業務版から個人版へ情報の経路を作らないためである。手順は [SKILL.md](../plugins/craft/skills/reflect/SKILL.md) にある。plugin からこの文書は読めないので、足すときの順と「失敗が起きた所 → 足す先」の表の要点は SKILL.md にも書き、変えるときは両方を直す。

| 採らなかった記録の置き場所 | 理由 |
|---|---|
| 教訓をすべて halkn/agent-harness の issue に集める | ほかのリポジトリの内容が公開のリポジトリに載る。業務版と個人版の間に情報の経路ができる |
| リポジトリのファイル（`docs/lessons.md` など） | 記録のたびに commit と PR が要り、ほかのリポジトリで作業しているときに書けない。載せた内容は git の履歴に残る |
| Claude Code の memory | 手元とクラウドで残る場所が違い、リポジトリごとに分かれるので、回数を数えられない |

足すときは pstack の [`correct`](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) の順で、次の上から当てる。

1. 設計や境界を変えて、起きないようにする
2. 型・lint・CI・hook で止める。エラーには直し方を書く
3. 振る舞いのテストで落とす
4. 残った状況判断だけを文章（skill・規範）に書く

文章に書くのは4だけである。新しい検査は過去の実際の失敗で落ちることを確かめてから入れる。

| 失敗が起きた所 | 足す先 |
|---|---|
| 既存の skill の中 | その skill を直す |
| 特定の場面だが、受け持つ skill が無い | その場面の skill を1つ書く |
| 複数の skill をまたぐ流れの順番 | その流れを1つの skill にする |
| 場面を問わない | `rules.md` に足し、代わりに1つ消すか検査へ移す |

skill は pstack の authoring の規則に従って短く書く。決定を変える文だけを残し、理由は誤解される規則にだけ書き、ほかの skill の内容は書き写さずに指す。開発以外の場面（資料の照合、合意の確認など）は pstack に前例が無いので、実際に2回起きた失敗から書く。

## 確かめる側を分けるのは、間違いの費用が高い作業だけにする

pstack は作った作業を別ベンダーのモデルに見直させる。agent-harness は Claude だけで動くので、分けられるのは別のコンテキストまでである。別のコンテキストの subagent に、作業の会話でなく成果物と合格条件だけを渡す。同じ系統のモデルなので、モデルの癖による見落としは残る。

分けるのは、取り返しの付かない操作の前と、人の判断を代わりに行う出力（レビュー、要件との照合）だけにする。Shipping の playbook が commit の前に行うレビューは、このレビューに当たる。`/craft:no-comments` も、コメントを残すかという人の判断を代わりに行うので分ける。費用が掛かるのは、利用者が起動したときだけである。それ以外の作業を既定で分けないのは、トークンの費用がほぼ倍になるためである。

## eval は既存の手順に、適用外の対照と transcript での判定を足す

規範の eval の手順と削除基準は [plugins/craft/evals/README.md](../plugins/craft/evals/README.md) にある。pstack の Eval playbook から次を取り入れる。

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
| pstack の `show-me-your-work`（長時間や無人の作業の判断のログ）を先に置く | 判断を後から追えなかった失敗の記録が無い。Mode は止める位置まで止まらずに進むが、その途中の判断を追えずに困ったことが2回記録されたら足す |
| commit の前のレビュー以外の確かめる作業も、既定で別の subagent に回す | 費用がほぼ倍になる。モデルの系統が同じなので、分けても見落としは残る |

## 参照

- [pstack](https://github.com/cursor/plugins/tree/main/pstack)
- [pstack: ガイド](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/README.md)
- [pstack: Make it yours](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/09-make-it-yours.md)
- [pstack: Eval playbook](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/eval.md)
- [リポジトリの構成と変更基準](../CLAUDE.md)
- [作業の規範](../plugins/craft/rules.md)

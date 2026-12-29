# Shipping

始めに決めた止める位置まで、間で返答を終えずに進め、そこで止める。skill や subagent が background で動くなら、完了の通知が届いたところで、結果の報告で終えずに続きを進める。merge は止める位置が merge のときだけ行う。

1. diff を読み、依頼の範囲外の変更・デバッグの残り・整形だけの変更を外す。始める前から作業ツリーにあった、依頼と関係の無い差分は、消さずに残して commit に含めない。リポジトリの検査（CLAUDE.md や CI の設定にあるもの）を回し、落ちたら直す。テスト以外のコードで、関数・型・ファイルを新しく足すか構造を変えた diff なら（既存の関数への数行の追加やテストの追加だけでは当てない）、`simplify` の skill があれば当て、依頼の範囲に入る指摘だけを直す。
2. commit の前に、diff を別のコンテキストでレビューする。省くのは、振る舞いもエージェントへの指示も変わらない diff（人が読む文書・説明のコメント・その誤字）だけで、自分で diff を読み直し、省いたことと理由を返答と PR に書く。行数の少なさでは省かない（権限・CI・hook・lint・skill・CLAUDE.md の数行の変更でも、重い見落としが出る）。依存の版・lock ファイルと、lint の抑止や inline metadata のような道具が読むコメントは、振る舞いの変更として扱う。既に commit した変更を PR にするなら、PR に入る diff をレビューする。新しいファイルは `git diff` に出ないので、先に `git add -N <file>` で出るようにする。merge だけの依頼では行わない。
   - `code-review` の skill を、level を明示して当てる（省くと前に使った level になる）。level は `high` にし、SKILL.md の「進め方」に書かれた effort が `xhigh` か `max` なら、それに合わせる。`ultra` は使わない。skill が無ければ subagent に、effort を同じ値にして、作業の経緯は渡さず、diff の範囲・目的・完了条件だけを渡し、壊れる入力や操作を実行して示すよう頼む。どちらも使えなければ自分で diff を読み直し、別のコンテキストでは見ていないと返す
   - 直すのは、テスト・再現のコマンド・出力で自分が確かめられ、依頼の範囲に入る指摘だけ。確かめられない指摘は直さず、理由を返す
   - 直したら 1 の検査を回し直す。レビューのやり直しは、直しが設計や公開 API を変えたときに 1 回だけ
3. 今のブランチが既定のブランチなら、変更に合う名前の作業ブランチを切る。commit は、それぞれで検査が通る小さな単位に分け、メッセージはリポジトリの既存の形（`git log`）に合わせる。commit で止めるなら、ここまで。
4. 作業ブランチだけを push する。push 済みのブランチは書き換えず、commit を積む。push で止めるなら、ここまで。
5. PR を ready で開く（`--draft` を付けない）。ブランチに PR が既にあれば作らず、それを使う。本文を書く前に、リポジトリの既存の PR を本文まで読む（`gh pr list --state merged --limit 3 --json title,body`。`--json` を付けないとタイトルしか出ない）。タイトルと本文の見出しは、既存の PR や PR のテンプレートに形があれば合わせる。無ければ、本文は 40 行以内で次の見出しを順に置き、中身の無い見出しは消す。PR で止めるなら、下の「checks の結果」のとおりに合否を取って、ここまで。
   - `## Why`: 目的。issue があれば `Closes #<番号>`
   - `## What changed`
   - `## Tradeoffs`: レビューで聞かれそうな、採らなかった案だけ
   - `## Verification`: 回したコマンドと結果、レビューの方法（`code-review` なら level も）と指摘・直したものの数、確かめていないもの
6. merge するのは、利用者が番号・URL・ブランチで名指しした PR か、この依頼で作った PR だけにする。当てはまる PR が複数あれば聞く。base が既定のブランチでない PR は merge せず、そう返す（merge しても base のブランチに入るだけで、既定のブランチには届かない）。
7. `gh pr checks <pr> --watch` で checks の結果を待つ。未登録なら下の「checks の結果」と同じに取り直し、それでも未登録なら、この PR の base と diff で動くはずの CI が設定に無いとき（CI が無い、`paths` などの条件に当たらない）だけ次へ進み、あれば merge せずに返す。checks が落ちたら、原因がこの PR の diff にあれば直し、その直しに 2 のレビューを当ててから同じブランチに commit を積み、push して待ち直す。原因が PR の外にあれば merge せずに返す。`--admin` で保護を越えない。
8. 既定のブランチの `git log` に残る merge の形（merge commit・squash・rebase）に合わせて、`gh pr merge <pr>` に `--merge`・`--squash`・`--rebase` のどれかを付けて実行する。`--auto` は付けない（auto-merge の予約は merge ではない）。
9. `gh pr view <pr> --json state,mergedAt,baseRefName` で読み戻し、`state` が `MERGED`、`baseRefName` が既定のブランチであることを確かめる。merge のコマンドの成功表示で代えない（merge queue に入っただけでも成功と表示される）。

**checks の結果**（PR で止めるとき）:

- `gh pr checks <pr> --watch` を、コマンドの実行時間の上限を 2 分にして回し、合否を返す。上限までに終わらなければ、残ったコマンドを止めて「実行中」と返し、待ち続けない
- `no checks reported` で落ちたら、checks がまだ登録されていない。20 秒置いて 1 回だけ取り直し、それでも同じなら「checks 無し」と返す
- checks が落ちたら、落ちた check の名前と、ログから読めた原因を返す。直しの commit は積まない

**返答の項目:** 止めた位置、レビューの方法（`code-review` と level・subagent・自分・省いた理由）と指摘の数・直したもの・直さなかったものと理由、commit と push をしたブランチ、PR の URL、checks の状態、merge したなら読み戻した `state`・`mergedAt`・`baseRefName`。checks やレビューを続けて見る必要があれば、利用者が `/steward` で始められると添える。

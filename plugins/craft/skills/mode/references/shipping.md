# Shipping

始めに決めた止める位置まで、間で返答を終えずに進め、そこで止める。merge は止める位置が merge のときだけ行う。

1. diff を読み、依頼の範囲外の変更・デバッグの残り・整形だけの変更を外す。始める前から作業ツリーにあった、依頼と関係の無い差分は、消さずに残して commit に含めない。リポジトリの検査（CLAUDE.md や CI の設定にあるもの）を回し、落ちたら直す。`simplify`・`code-review` の skill があれば diff に当て、依頼の範囲に入る指摘だけを直して 2 へ進む。skill が background で動くなら、完了の通知が届いたところで、指摘の報告で終えずに続きを進める。
2. 今のブランチが既定のブランチなら、変更に合う名前の作業ブランチを切る。commit は、それぞれで検査が通る小さな単位に分け、メッセージはリポジトリの既存の形（`git log`）に合わせる。commit で止めるなら、ここまで。
3. 作業ブランチだけを push する。push 済みのブランチは書き換えず、commit を積む。push で止めるなら、ここまで。
4. PR を ready で開く（`--draft` を付けない）。ブランチに PR が既にあれば作らず、それを使う。タイトルと本文の見出しは、リポジトリの既存の PR（`gh pr list --state merged`）や PR のテンプレートに形があれば合わせる。無ければ、本文は 40 行以内で次の見出しを順に置き、中身の無い見出しは消す。PR で止めるなら、ここまで。checks の結果は待たず、その時点の `gh pr checks <pr>` を返す。
   - `## Why`: 目的。issue があれば `Closes #<番号>`
   - `## What changed`
   - `## Tradeoffs`: レビューで聞かれそうな、採らなかった案だけ
   - `## Verification`: 回したコマンドと結果、確かめていないもの
5. merge するのは、利用者が番号・URL・ブランチで名指しした PR か、この依頼で作った PR だけにする。当てはまる PR が複数あれば聞く。base が既定のブランチでない PR は merge せず、そう返す（merge しても base のブランチに入るだけで、既定のブランチには届かない）。
6. `gh pr checks <pr> --watch` で checks の結果を待つ。落ちたら、原因がこの PR の diff にあれば直して同じブランチに commit を積み、push して待ち直す。原因が PR の外にあれば merge せずに返す。`--admin` で保護を越えない。
7. 既定のブランチの `git log` に残る merge の形（merge commit・squash・rebase）に合わせて、`gh pr merge <pr>` に `--merge`・`--squash`・`--rebase` のどれかを付けて実行する。`--auto` は付けない（auto-merge の予約は merge ではない）。
8. `gh pr view <pr> --json state,mergedAt,baseRefName` で読み戻し、`state` が `MERGED`、`baseRefName` が既定のブランチであることを確かめる。merge のコマンドの成功表示で代えない（merge queue に入っただけでも成功と表示される）。

**返答の項目:** 止めた位置、commit と push をしたブランチ、PR の URL、checks の状態、merge したなら読み戻した `state`・`mergedAt`・`baseRefName`。checks やレビューを続けて見る必要があれば、利用者が `/steward` で始められると添える。

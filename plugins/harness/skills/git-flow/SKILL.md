---
name: git-flow
license: MIT
description: ブランチ作成から commit・push・PR 作成・マージまでの Git 作業手順（GitHub は gh、Azure DevOps は az repos）。ブランチ名とコミットメッセージの規約、PR 本文の書き方、issue・work item の紐付け、CI の結果の報告、マージの方式を含む。git でコミットする・ブランチを切る・push する・PR を出す・マージするといった操作を求められたとき、および実装タスクの完了後にその変更をコミットするときに使う。「これをコミットして」「PR にして」のように「git」という語が無い依頼も含む。
---

# Git 作業手順

## 適用範囲

この skill は、ホストの操作と Git の規約を扱う。ホスティング先は GitHub（`gh`）と Azure DevOps（`az repos`）。ホストごとの手順は `references/github.md` と `references/azure-devops.md` にあり、どちらを使うかは「リモートの確認」で決める。

push してよいブランチ、push 済みの履歴の書き換え、merge と main/master を変える操作、他の worktree の扱いは、harness plugin の規範（SessionStart で渡される「作業の規範」の Git の節）に従う。規範とこの skill が食い違ったら規範が正。

## コマンドの使い分け

- ブランチ切替は `git switch`、ファイル復元は `git restore` を使う。`git checkout` は使わない
  - 理由: `git checkout` は「ブランチ切替」と「ファイル破棄」を 1 コマンドに持ち、引数を 1 つ間違えるだけで未コミット変更が消える
- PR・issue・CI の操作は、ホストの CLI（GitHub は `gh`、Azure DevOps は `az`。PR は `az repos`、パイプラインは `az pipelines`、work item は `az boards`）を使う。ブラウザや Web UI の手順を案内しない
- git のネットワーク系（`push` / `fetch` / `clone` / `ls-remote`）と `gh`・`az` は、作業ディレクトリで、何も前置きせず 1 コマンドだけで実行する。例えば次の形にしない。ここに無い形でも、環境の規則（グローバル設定・hook）に拒否されたらその規則に従う
  - `cd` を前置きする。パイプ・`&&`・`;`・`$(...)` で他のコマンドとつなぐ
  - ファイルへリダイレクトする（`2>/dev/null` を含む）。fd を複製するだけの `2>&1` は使える
  - 絶対パス・`~`・`..` を `git clone` の行き先にする。行き先は作業ディレクトリ内の gitignore された場所（例: `.scratch/`）にする
  - 出力を絞るときは、ツール自身のオプションを使う（`gh ... --json <fields> --jq <expr>`、`az ... --query <expr> -o tsv`、`git log -n` / `--format`）
  - 理由: sandbox を使う環境では、ネットワークと認証情報への経路を、行頭に置いた単体のコマンドにだけ開けていることが多い。`cd` やリダイレクトを含む呼び出しは丸ごと sandbox の中で動き、通信や認証情報の読取に失敗する
- 作業ディレクトリと別のリポジトリが対象のときも `cd` で移動しない
  - GitHub の操作は `gh` に `--repo <owner>/<repo>`（`-R`）を付ける。`gh api` には `--repo` が無いので、パスに `repos/<owner>/<repo>/...` を書く
  - Azure DevOps の操作は `references/azure-devops.md` の「前提」にある引数で対象を指定する
  - 同じリポジトリの別の worktree にあるブランチは、ref を共有しているので作業ディレクトリから `git push -u origin <branch>` で push できる
  - 別のリポジトリへの git のネットワーク系は、そのリポジトリで起動したセッションから行うか、ユーザーに頼む
- 証明書・TLS・認証情報・設定ファイル読取のエラーが出たら、まず上の形で打ち直す。それでも失敗したときだけ、環境の制約として報告する
  - 理由: 形の問題を環境の制約と取り違えると、実行できるはずのコマンドをユーザーに投げ返すことになる

## 依頼の範囲

- コミット・push・PR 作成は、作業前に `git switch -c <branch>` で作ったブランチ上で行う。命名は「ブランチ名」に従う
- 「コミットして」は commit までで、push や PR を含まない
- PR 作成まで依頼された場合は、ブランチ作成から PR 作成と CI の結果の報告まで（レビューを依頼されていればそれも含む）を途中確認なしで実施する。レビューの指摘も、対応の可否を自分で決めて進め、決めた内容を最後にまとめて報告する。意図や仕様が断定できない指摘だけを確認事項として残す
- 順序は commit → push → レビュー → PR 作成 → CI の結果の報告。レビューは、ユーザーが依頼したときだけ `self-review` skill の手順で通す。`self-review` は push 済みのブランチを前提にしている
- PR を作ったら、ホストの reference に CI の待ち方があれば（今は `references/github.md` だけ）、それに従ってチェックが終わるまで待ち、PR の URL と一緒に成否を報告する。失敗したチェックは名前と原因の手がかりを添える。待った後もマージはしない
  - 理由: PR を作った直後、ユーザーはほぼ毎回 CI の結果を求めて頼み直している

## リモートの確認

PR 作成の CLI も issue・work item の紐付け記法もホストで違うので、作業前にリモートを確認する。

```bash
git remote -v
```

`git remote get-url origin` でもよいが、`git remote -v` ならリモートが複数あるケースもまとめて見える。`origin` 以外に push する構成なら、その push 先の URL で判定する。

push 先の URL のホスト名で、使う reference を決める。

| ホスト名 | ホスティング | 手順 |
|---|---|---|
| `github.com` | GitHub | `references/github.md`（`gh`） |
| `dev.azure.com`・`ssh.dev.azure.com`・`*.visualstudio.com` | Azure DevOps（Azure Repos） | `references/azure-devops.md`（`az repos`） |
| それ以外（GitLab・Azure DevOps Server を含む社内の自前ホスティングなど） | — | 推測で CLI を叩かず、ユーザーに確認する |

表に無いホストで確認を挟むのは、誤ったホストの CLI は失敗するだけで済むが、記法を誤ったコミットは履歴に残るため。Azure DevOps Server（オンプレミス）は `az repos` に対応していない（learn.microsoft.com の「Complete a pull request」、2026-11 時点）ので、3 行目として扱う。

同一セッション内でも、リポジトリを跨いだら確認をやり直す。

## ブランチ名

`<種別>/<内容>` の形。種別は変更の性質から選び、内容は kebab-case の短い英語にする。

```text
feat/inline-images
fix/statusline-right-align
refactor/rules-to-skill
docs/claude-md-conciseness
chore/bump-lockfile
```

種別は `feat` / `fix` / `refactor` / `docs` / `chore` を基本にする。コミットメッセージの prefix と揃えると、ブランチと履歴の対応が追える。

`git branch -a` で既存のブランチ名を見て、そのリポジトリの慣習が違えばそちらに合わせる。ここに書いた規約はデフォルト。

他の worktree が使用中のブランチには `git switch` できない。`--ignore-other-worktrees` で無理に通さず、別のブランチ名で作業を始めるか、ユーザーに確認する。

## コミットメッセージ

小文字の conventional 形式の prefix + 短い英語要約。

```text
<prefix>: <summary>.
```

prefix は `fix:` / `add:` / `feat:` / `refactor:` / `docs:` / `chore:` などを使う。要約は 1 つのツール・1 つのテーマに絞る。

**例:**

```text
fix: python lsp settings.
add: fzf keybindings for git branch switch.
refactor: split nvim plugin specs by domain.
```

コミット対象のリポジトリに既存の履歴があるときは、`git log --oneline -20` で実際の書式を確認し、そちらに合わせる。ここに書いた規約はデフォルトであって、リポジトリ固有の慣習が優先される。

issue・work item の参照記法はホストで違う。ホストの reference に書いている。

## PR 本文の共通要件

**リポジトリに PR テンプレートがあれば、それが最優先**。テンプレートはそのリポジトリのレビュアーが「PR にこれを書いてほしい」と明示した合意なので、こちらの既定の書式より優先する。テンプレートの見出し・チェックリストの項目を勝手に削らず、構造を保ったまま埋める。埋められない項目は消さずに、理由を一言添えるか未チェックのまま残してレビュアーに判断を委ねる。

テンプレートの置き場所はホストで違う。探し方と、CLI から渡す方法はホストの reference を見ること。

テンプレートが無い場合は、以下を書く。

- **変更理由** — 何を解決するのか
- **影響範囲** — どのコンポーネント・ディレクトリに及ぶか
- **確認手順** — 実行した検証コマンドと結果
- **採らなかった案** — レビュアーが「なぜ〜にしなかったのか」と聞いてきそうな案と、採らなかった理由だけ。無ければ項目ごと省く。理由: 本文に無いと、レビュアーは同じ案をコメントで聞き直す

本文は 40 行以内に収める。検証のログ・コマンドの長い出力・長い表は本文に貼らず、確認手順にはコマンドと結果の要約（成否・件数）だけを書く。理由: 本文が長いと、判断に要る変更理由と影響範囲が埋もれる。

- GitHub では、全文を PR の作成後に `gh pr comment` で PR のコメントに置き、本文の確認手順に「ログは PR のコメント」と書く。本文ファイルと同じ規則でファイルから渡す（`references/github.md` の「PR 作成」）
- `az repos pr` にはコメントのサブコマンドが無いので、Azure DevOps では全文を PR に置かず、ユーザーへの報告に添える
- リポジトリのファイルには置かない。理由: ログはその PR の時点の実測で、リポジトリに残すと後から現在の事実として読まれる

テンプレートがある場合も、これらの内容がテンプレートの自由記述欄に収まるなら書く。テンプレートの項目と重複するなら繰り返さない。

採らなかった案と本文の長さの決まりは pstack（Copyright (c) 2026 Lauren Tan. MIT License、全文は [LICENSE-pstack](references/LICENSE-pstack)）を参考にした。

見た目が変わる変更のときだけスクリーンショットを添える。

`~/.claude/plans/*.md` に計画ファイルがあれば、commit メッセージや PR 本文の下書き、受け入れ条件の元ネタとして使ってよい。

## マージ

「CI 通ったらマージして」のように CI の成功を条件にした依頼は、対象の PR が特定できていれば（同じ依頼で作った PR を含む）明示の依頼として扱う。全てのチェックが pass したらマージし、失敗か pending のチェックがあればマージせずに報告する。理由: 条件が満たされたときの操作まで名指しされており、推定でマージするのとは違う。

1. **対象の PR を特定する** — 依頼で PR 番号（Azure DevOps では PR の ID）かブランチが名指しされていなければ、マージせずに確認する。`gh pr merge` は引数を省くと現在のブランチの PR を選ぶ。PR の一覧（`gh pr list`・`az repos pr list`）から推定して選ぶのも同じで、推定で実行しない
1. **CI の状態を確認する** — 失敗しているチェック（Azure DevOps ではブランチポリシーの評価）があればマージせず報告する。ブランチ保護で必須チェックが設定されていれば CLI 側も弾くが、弾かれない設定のリポジトリもある
1. **マージ方式を決める** — 既定は履歴を保持する通常の merge。squash / rebase はリポジトリの方針として指定されているときに使う
1. **マージする** — コマンドはホストの reference を見る

マージ方式はリポジトリ側の指定が優先される。対象リポジトリの CLAUDE.md / AGENTS.md、ブランチ保護設定（Azure DevOps ではブランチポリシーのマージ方式の制限）、既存の履歴（`git log --oneline --merges -10` でマージコミットの有無を見る）のいずれかに方針が読み取れれば、そちらに従う。

ソースブランチの削除はマージと同時に指示されたときだけ行う。他の作業ツリーがそのブランチを使っている可能性があるため、既定では消さない。

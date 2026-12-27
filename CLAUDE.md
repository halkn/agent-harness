# CLAUDE.md

## リポジトリの目的

Claude Code 用の個人のハーネス。規範と skill を plugin マーケットプレイス `halkn` だけで配り、手元の Claude Code とクラウドセッションで同じものを効かせる。仕組みは小さく保ち、規範は効き目を eval で確かめ、効いていないものは消す。

## 構成

- `.claude-plugin/marketplace.json` — マーケットプレイス `halkn`。plugin のマニフェストはここのエントリだけ
- `plugins/craft/` — 開発に使う plugin
  - `rules.md` — 短い共通規範。`hooks/hooks.json` が SessionStart と SubagentStart で渡す（SubagentStart は `hooks/subagent-rules.sh` が JSON に包む）
  - `skills/` — どれも明示起動だけ。`mode/`（開発の Mode と playbook）、`no-comments/`（コメントの見直し）、`reflect/`（会話の振り返り）、`no-prose/`（エージェント向けの文章の棚卸し）
  - `references/` — Mode と no-comments が読む開発の原則。常駐させない
  - `evals/` — 規範の eval と、skill ごとの eval
- `plugins/studio/` — 資料を作る、明示起動専用の plugin。規範と hook は持たず、入口は `skills/create/`（`/studio:create`）だけ。見た目と図の基準・CSS・作例・表示の検査は skill の中に置く。`evals/create/` に eval と、それを回す `run.sh` がある
- `docs/design.md` — ハーネスの設計。構成・規範・skill を変える前に読む
- `scripts/check-plugins.py` — `claude plugin validate` が見ない構成の検査（項目と理由は冒頭）。テストは `scripts/test_check_plugins.py`
- `scripts/validate-plugins.ts` — `claude plugin validate` をマーケットプレイスと plugin ごとに回す
- `prek.toml` — 検査の定義。ツールの版は `package.json` と `pyproject.toml`
- `scripts/test_check_display.py` — studio の表示の検査と作例のテスト
- `README.md` — 利用者向けの入れ方

plugin 名 `craft`・`studio` とマーケットプレイス名 `halkn` は、利用者の `enabledPlugins` に `craft@halkn` の形で残るので変えない。plugin を分ける基準は `docs/design.md` にある。

## plugin の作り方の基準

- plugin は `plugins/<name>/.claude-plugin/plugin.json` も `version` も持たず、マーケットプレイスのエントリを `strict: false` にする。コンポーネントは既定の置き場所（`skills/`・`hooks/hooks.json`・`evals/`）に置き、エントリで指定しない。理由は `scripts/check-plugins.py` の冒頭にある
- 明示起動専用の plugin は、`scripts/check-plugins.py` の `EXPLICIT_ONLY` に名前を足す。`rules.md` と hook を置かず、すべての skill に `disable-model-invocation: true` を付ける
- 外部の資料を参考にしたら著作権表示を置く。skill なら skill の中（`references/LICENSE-*` か `LICENSES/`）、skill の外のファイル（`plugins/craft/references/` など）なら同じディレクトリの `LICENSE-*`

## 規範（`plugins/<name>/rules.md`）

- SessionStart hook の出力の上限に収める（`check-plugins.py` が plugin ごとに見る）
- craft には個人の言語・ツールの好みを書かない。それは `~/.claude/CLAUDE.md` に置く
- 秘密情報と個人を特定できる情報（メールアドレスなど）を書かない。このリポジトリは公開している
- ローカルの端末に限る規範（sandbox・hook・dotfiles のツールの前提）は、クラウドセッションにも届くので、ここでなく dotfiles の CLAUDE.md に置く

## 規範の eval

規範を足す・変える・消す前と、eval を回す・結果を判定する・ケースや grader を触る前に、`plugins/craft/evals/README.md`（ケースの作り方・コマンド・判定の基準）を読む。skill の eval は `plugins/craft/evals/<skill>/README.md`、studio の eval は `plugins/studio/evals/create/README.md` も読む。

- 回すのは変更に関係するケースだけにする。回す前に、ケース × arm × runs の数と、過去の結果の `costUsd` から見積もった費用を示し、`--max-cost-usd` で上限を付ける
- 手元の端末で回す（子の claude の認証が要り、クラウドセッションでは回らない）。Claude の Bash の sandbox でも `claude` が動かないので、`! <command>` の 1 行を示して利用者に頼む
- 規範を消す基準は実行の前に決める。境界の規範（push・merge・外部への送信など）は保険なので、eval で差が出なくても消さない

## CI

検査の定義は `prek.toml` だけに置く。CI（`.github/workflows/ci.yml`）も手元も同じコマンドで全部を回す:

```bash
npm ci                # 最初と、package-lock.json が変わったとき
npm run check
npm run check -- <id> # 1 つだけ回す。id は prek.toml にある
```

- `npx prek run <id>` で回さない。`--all-files` が無いと、未ステージの変更を退避して前の内容を検査する
- 検査を足す・変えるときは `prek.toml` を直し、`ci.yml` には書かない
- ツールの版は `package.json`、npm に無いもの（arbitre・shuck）と Python の依存は `pyproject.toml` で固定する。グローバルに入れた別の版で結果を判断しない
- `claude-plugin-validate` は、Claude の Bash の sandbox で `claude` が動かず落ちる。CI の結果で見るか、`! npm run check` で利用者に頼む
- `uv run` の検査は、Claude の Bash の sandbox から pypi.org に届かず落ちることがある。`UV_OFFLINE=1` を付けてキャッシュで回し、キャッシュに無ければ `! npm run check` で利用者に頼む
- `prek install` を実行しない。`core.hooksPath` を設定した端末では、共有の hook 置き場に書き込み、既にある `pre-push` を `.legacy` に退避させるので、ほかのリポジトリにも効く
- commit の前に、shellscript は `uv run shuck format <file>`、YAML と Markdown の中の YAML は `npx ryl format --markdown .` で整形する
- `uses:` は `actions/*` も含めて 40 桁のコミット SHA で固定し、`# vX.Y.Z` の形で完全な版のタグを添える（タグは付け替えられる）。SHA は `git ls-remote --tags https://github.com/<owner>/<repo>.git` の、注釈付きタグなら `^{}` の行の値
- 積んだ PR の base を `main` に変えても CI は動き直さない（`pull_request` の既定の種類に base の変更が無い）。`git fetch origin` の後、`git merge-tree --write-tree origin/main <head>` が CI の通った head の tree（`git rev-parse '<head>^{tree}'`）と同じなら、CI を動かし直さなくてよい（merge は指示されたときだけ）
- Dependabot（`.github/dependabot.yml`）が action・npm・uv の版を上げる。手で上げるのは、`ci.yml` の `setup-uv` の `version` と `setup-node` の `node-version` だけ
- `.rumdl.toml`・`.ryl.toml`・`shuck.toml` はリポジトリに置く。どのツールもユーザーの設定とマージしないので、無いと CI とローカルで結果がずれる

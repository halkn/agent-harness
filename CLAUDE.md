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
- `package.json`・`pnpm-lock.yaml` — pnpm で入れる検査ツール（`rumdl`・`ryl`・`shuck`）と Node（`devEngines.runtime`）の版と、検査のコマンド
- `scripts/check-plugins.py` — `claude plugin validate` が見ない構成の検査（項目と理由は冒頭）。テストは `scripts/test_check_plugins.py`
- `scripts/check-display.test.mjs` — studio の表示の検査と作例のテスト
- `README.md` — 利用者向けの入れ方

plugin 名 `craft`・`studio` とマーケットプレイス名 `halkn` は、利用者の `enabledPlugins` に `craft@halkn` の形で残るので変えない。plugin を分ける基準は `docs/design.md` にある。

## plugin の作り方の基準

- plugin は `plugins/<name>/.claude-plugin/plugin.json` も `version` も持たず、マーケットプレイスのエントリを `strict: false` にする。コンポーネントは既定の置き場所（`skills/`・`hooks/hooks.json`・`evals/`）に置き、エントリで指定しない。理由は `scripts/check-plugins.py` の冒頭にある
- 明示起動専用の plugin は、`scripts/check-plugins.py` の `EXPLICIT_ONLY` に名前を足す。`rules.md` と hook を置かず、すべての skill に `disable-model-invocation: true` を付ける
- skill に置くスクリプトは、利用者の端末にあるものだけで動かす。`node` と `python3` を直接呼ばない（リポジトリの `pnpm install` は plugin の利用者に届かない）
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

`.github/workflows/ci.yml` が PR ごとに回す検査を、ローカルでは次で回す:

```bash
pnpm install        # 初回と、package.json か pnpm-lock.yaml が変わったとき
pnpm run verify     # rumdl・ryl・shuck と、studio の表示の検査のテスト
uv run scripts/check-plugins.py
uv run --no-project --with-requirements scripts/check-plugins.py --with-requirements scripts/test_check_plugins.py pytest scripts
claude plugin validate --strict .
for d in plugins/*/; do if [[ -d ${d}skills || -d ${d}agents || -d ${d}commands ]]; then claude plugin validate --strict "$d"; fi; done
```

- pnpm のほかに `uv`・`claude` が要る。pnpm は `package.json` の `packageManager` の版に自分で切り替わる。`rumdl`・`ryl`・`shuck` は `aqua:` で GitHub のリリースのバイナリを入れる。studio のテストと eval の集計が使う `node` も、`devEngines.runtime` の版を pnpm が入れるので、別に用意しなくてよい。`ryl` と `shuck` の配布に darwin-x64 が無いので、Intel の Mac は対象外
- `verify` は `check:` で始まる scripts を、途中で落ちても最後まで回す。1 つずつも回せる（`pnpm run check:markdown` など）。PR の行に注釈は付かないので、違反は CI の `verify` ジョブのログで見る
- `pnpm install` は、Claude の Bash の sandbox から GitHub と npm のレジストリに届かない。`! pnpm install` で利用者に頼む。入れた後の `pnpm run verify` は sandbox の中で動く
- ツールを足すときは `aqua:<owner>/<repo>@<版>` で owner まで書く。PyPI や npm の同名のパッケージは別物のことがある（PyPI の `shuck` は別のツール）
- `claude plugin validate` の 2 行は、Claude の Bash の sandbox に `claude` が無く動かない。CI の結果で見るか、`! <command>` で利用者に頼む
- `pytest` の行は、Claude の Bash の sandbox から pypi.org に届かず落ちることがある。`uv run --offline` にしてキャッシュで回し、キャッシュに無ければ `! <command>` で利用者に頼む
- commit の前に、shellscript は `pnpm run fix:shell-format`、YAML と Markdown の中の YAML は `pnpm run fix:yaml-format` で整形する
- `uses:` は `actions/*` も含めて 40 桁のコミット SHA で固定し、`# vX.Y.Z` の形で完全な版のタグを添える（タグは付け替えられる）。SHA は `git ls-remote --tags https://github.com/<owner>/<repo>.git` の、注釈付きタグなら `^{}` の行の値
- 積んだ PR の base を `main` に変えても CI は動き直さない（`pull_request` の既定の種類に base の変更が無い）。`git fetch origin` の後、`git merge-tree --write-tree origin/main <head>` が CI の通った head の tree（`git rev-parse '<head>^{tree}'`）と同じなら、CI を動かし直さなくてよい（merge は指示されたときだけ）
- Dependabot（`.github/dependabot.yml`）が上げるのは action だけ。`package.json` の `packageManager` と `devDependencies`（`pnpm outdated` で見て、`pnpm update --latest` で上げる）と `devEngines.runtime`（`pnpm runtime set node <版>` で上げる）、action の入力で固定した版（`setup-uv` の `version`、`setup-node` の `node-version`）、`CLAUDE_CODE_VERSION`、`scripts/*.py` の inline metadata の依存は手で上げる
- `.rumdl.toml`・`.ryl.toml`・`shuck.toml` はリポジトリに置く。`.ryl.toml` は `pnpm-lock.yaml` を除外する（pnpm の書式が `braces` の規則と合わない）。どのツールもユーザーの設定とマージしないので、無いと CI とローカルで結果がずれる

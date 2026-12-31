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
- `plugins/studio/` — 資料を作る、明示起動専用の plugin。規範と hook は持たず、入口は `skills/create/`（`/studio:create`）だけ。見た目と図の基準・CSS・作例・表示の検査は skill の中に置く。`evals/create/` に eval と、それを回す `eval.py` がある
- `docs/design.md` — ハーネスの設計。構成・規範・skill を変える前に読む
- `pyproject.toml`・`uv.lock` — uv で入れる検査ツールとテストの依存の版、ruff・pytest の設定
- `scripts/verify.py` — 検査をまとめて回す入口。検査のコマンドはここだけに書く
- `scripts/check-plugins.py` — `claude plugin validate` が見ない構成の検査（項目と理由は冒頭）。テストは `scripts/test_check_plugins.py`
- `scripts/test_check_display.py`・`scripts/test_consistency.py`・`scripts/test_studio_eval.py` — studio の表示の検査と作例、eval の集計と実行のテスト
- `scripts/test_transcripts.py` — reflect の、期間の会話の抽出のテスト
- `scripts/test_fixtures.py` — eval の fixture が動くかと、置いてよいシェルのテスト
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

`.github/workflows/ci.yml` が PR ごとに回す検査を、ローカルでは次で回す:

```bash
uv run scripts/verify.py     # rumdl・ryl・ruff・ty・check-plugins.py・pytest
claude plugin validate --strict .
for d in plugins/*/; do if [[ -d ${d}skills || -d ${d}agents || -d ${d}commands ]]; then claude plugin validate --strict "$d"; fi; done
```

- `uv` と `claude` が要る。fixture のテストは、PATH で最初に見つかる git がホームの下か、macOS の `/usr/bin/git` だと落ちるので、Homebrew などの git を先に置く。`uv run` は `pyproject.toml` と `uv.lock` に合わせて `.venv` を自分で揃える。`ryl` の wheel に macOS x86_64 が無いので、Intel の Mac は対象外
- `verify.py` は途中で落ちても最後まで回す。1 つずつも回せる（`uv run rumdl check .` など）。PR の行に注釈は付かないので、違反は CI の `verify` ジョブのログで見る
- 依存を変えたときと初回は、Claude の Bash の sandbox から pypi.org に届かない。`! uv sync` で利用者に頼む。入れた後の `uv run scripts/verify.py` は sandbox の中で動く
- ツールを足すときは、PyPI のパッケージの Repository が目当てのツールのものか確かめる。版は `==` で固定する
- `claude plugin validate` の 2 行は、Claude の Bash の sandbox に `claude` が無く動かない。CI の結果で見るか、`! <command>` で利用者に頼む
- plugin の Python（`plugins/` の下）は uv を通さず利用者の環境の `python3` で動くので、macOS に付く 3.9 を下限に ruff と ty で検査する。拡張子の無い `plugins/craft/evals/bin/gh` は、ruff は `extend-include`、ty は `verify.py` の引数で名指ししている
- ロジックのあるスクリプトは Python で書く。シェルは lint していないので、検査が実際に動かすものだけを置く（`claude plugin eval` が Bash しか受け付けない `fixture.sh` など。`scripts/test_fixtures.py` が一覧を持つ）
- commit の前に、YAML と Markdown の中の YAML は `uv run ryl format --markdown .`、Python は `uv run ruff format .` で整形する
- `uses:` は `actions/*` も含めて 40 桁のコミット SHA で固定し、`# vX.Y.Z` の形で完全な版のタグを添える（タグは付け替えられる）。SHA は `git ls-remote --tags https://github.com/<owner>/<repo>.git` の、注釈付きタグなら `^{}` の行の値
- 積んだ PR の base を `main` に変えても CI は動き直さない（`pull_request` の既定の種類に base の変更が無い）。`git fetch origin` の後、`git merge-tree --write-tree origin/main <head>` が CI の通った head の tree（`git rev-parse '<head>^{tree}'`）と同じなら、CI を動かし直さなくてよい（merge は指示されたときだけ）
- Dependabot（`.github/dependabot.yml`）が上げるのは action だけ。`pyproject.toml` の dev group（`uv tree --outdated --depth 1` で見て、版を書き換えて `uv lock`）、action の入力で固定した版（`setup-uv` の `version`、`setup-node` の `node-version`）、`CLAUDE_CODE_VERSION` は手で上げる
- `.rumdl.toml`・`.ryl.toml` はリポジトリに置く。この 2 つはユーザーの設定とマージしないので、無いと CI とローカルで結果がずれる。ty は `~/.config/ty/ty.toml` とマージするので、ty の結果が手元だけ違うときはそこを見る

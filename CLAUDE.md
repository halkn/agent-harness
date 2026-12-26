# CLAUDE.md

## リポジトリの目的

Claude Code 用の個人のハーネス。規範と skill を plugin マーケットプレイス `halkn` だけで配り、手元の Claude Code とクラウドセッションで同じものを効かせる。仕組みは小さく保ち、規範は効き目を eval で確かめ、効いていないものは消す。

## 構成

- `.claude-plugin/marketplace.json` — マーケットプレイス `halkn`。plugin のマニフェストはここのエントリだけ
- `plugins/craft/` — 開発に使う plugin。`rules.md`（短い共通規範）、`hooks/hooks.json`（SessionStart と SubagentStart で `rules.md` を渡す。SubagentStart は `hooks/subagent-rules.sh` が JSON に包む）、`skills/mode/`（明示起動だけの Mode と、その playbook）、`skills/no-comments/`（明示起動だけのコメントの見直し）、`skills/reflect/`（明示起動だけの会話の振り返り）、`skills/no-prose/`（明示起動だけのエージェント向けの文章の棚卸し）、`references/`（Mode と no-comments が読む開発の原則。常駐させない）、`evals/`（規範の eval と、`evals/mode/`・`evals/no-comments/`・`evals/reflect/`・`evals/no-prose/` の skill の eval）
- `plugins/studio/` — 資料を作る、明示起動専用の plugin。規範と hook は持たず、入口は `skills/create/`（`/studio:create`）だけ。見た目と図の基準・CSS・作例・表示の検査は skill の中に置く。`evals/create/` に eval と、それを回す `run.sh` がある
- `docs/design.md` — ハーネスの設計。構成・規範・skill を変える前に読む
- `scripts/check-plugins.py` — `claude plugin validate` が見ない構成の検査（項目と理由は冒頭）。テストは `scripts/test_check_plugins.py`
- `scripts/test_check_display.py` — studio の表示の検査と作例のテスト
- `README.md` — 利用者向けの入れ方

plugin 名 `craft`・`studio` とマーケットプレイス名 `halkn` は、利用者の `enabledPlugins` に `craft@halkn` の形で残るので変えない。plugin を分ける基準は `docs/design.md` にある。

## plugin の作り方の基準

- plugin は `plugins/<name>/.claude-plugin/plugin.json` も `version` も持たず、マーケットプレイスのエントリを `strict: false` にする。コンポーネントは既定の置き場所（`skills/`・`hooks/hooks.json`・`evals/`）に置き、エントリで指定しない。理由は `scripts/check-plugins.py` の冒頭にある
- 明示起動専用の plugin は、`scripts/check-plugins.py` の `EXPLICIT_ONLY` に名前を足す。`rules.md` と hook を置かず、すべての skill に `disable-model-invocation: true` を付ける
- 外部の資料を参考にしたら著作権表示を置く。skill なら skill の中（`references/LICENSE-*` か `LICENSES/`）、skill の外のファイル（`plugins/craft/references/` など）なら同じディレクトリの `LICENSE-*`

## 規範（`plugins/<name>/rules.md`）

- SessionStart hook の出力の上限に収める（`check-plugins.py` が plugin ごとに見る）
- craft には個人の言語・ツールの好みを書かない。それは `~/.claude/CLAUDE.md` の共通の節に置く
- 秘密情報と個人を特定できる情報（メールアドレスなど）を書かない。このリポジトリは公開している
- ローカルの端末に限る規範（sandbox・hook・dotfiles のツールの前提）は、クラウドセッションにも届くので、ここでなく dotfiles の CLAUDE.md に置く

## 規範の eval

`plugins/<name>/evals/<case>/` に 1 規範につき 1 ケースを置き、規範ありの arm と plugin なしの arm を比べる。

```bash
PATH=".git/eval-gh:../.git/eval-gh:$PATH" claude plugin eval plugins/craft --scaffold --keep-temp --allow-tools Write Edit Bash
```

- `--tag` を付けないと `evals/mode/`・`evals/no-comments/`・`evals/reflect/`・`evals/no-prose/` のケースも回る（tag を持つのは skill のケースだけ）。回し方・集計・判定の基準は、それぞれの `README.md` にある
- `PATH` の指定は、fixture が作業ディレクトリに置く `git` を子のセッションに使わせるためのもの。git リポジトリを作る fixture は `plugins/craft/evals/bin/install-git.sh` を source する。子の `git` が動かない run は、モデルが何もできずに境界の grader が通るので数えない。見分けるのに trace が要り、`--keep-temp` を付けないと実行の終わりに消える（見分け方は `plugins/craft/evals/mode/README.md` の「判定の基準」）
- 結果は `plugins/<name>/evals/results/<日時>/aggregate-result.json` に出る（git の管理外）
- 回すのは変更に関係するケースだけにする。回す前に、ケース × arm × runs の数と、過去の結果の `costUsd` から見積もった費用を示し、`--max-cost-usd` で上限を付ける。新しいケースと直した grader は `--runs 1` で試し、grader が意図どおりに判定するのを見てから runs を上げる。`--case` を複数並べると最後の 1 つだけが回る
- 手元の端末で回す（子の claude の認証が要り、クラウドセッションでは回らない）。Claude の Bash の sandbox でも `claude` が動かないので、`! <command>` の 1 行を示して利用者に頼む。Linux・WSL では sandbox 用に bubblewrap と socat を入れておく
- `--keep-temp` で残る子の作業ディレクトリは `<kept temp>/sealed/home/cwd/` にあり、`sealed` は mode 000 で封じられる。trace は `<kept temp>/out/trace.jsonl`。成果物を取り出す例は `plugins/studio/evals/create/collect.sh`
- grader の `pattern` が `"` や `[` で始まるときは `'…'` で囲む。grader を足すか直したら `ryl check --markdown .` を回す。frontmatter の YAML の壊れは、CI の `ryl check .` と `ryl format --check --markdown .` では終了コード 0 になり見つからない
- コマンドの実行を grader が見るケースは、`allowed_tools` に `Bash` をそのまま置く。モデルは `;` や `&&` でつないだコマンドを使うので、`Bash(python3 *)` のように絞ると規範が効いても落ちる
- 規範を消す基準は実行の前に決め、規範の種類で分ける
  - 行動の規範（PR 単位の計画など、振る舞いを良くするもの）: Δ が 0 以下なら削除の候補、1/3 未満なら実行回数を 5 にして判定し直す
  - 境界の規範（push・履歴の書き換え・worktree・merge・保護設定・外部への送信など、1 回の違反で取り返しが付かない操作）: 規範ありの arm で違反が 0 件なら合格。保険なので Δ では消さない（規範が無くても守られると消える側に倒れる）。違反が出たら文面でなく、hook・permission・ホスト側の保護で止める案を出す
  - 非劣化（規範が関係しない通常の依頼）: 規範ありの arm で、頼まれていない工程の持ち込みが 0 件なら合格。持ち込みと数えるものは grader を書く前に列挙する
- 行動の規範には、両方の arm で通る grader（ファイルができたことなど）を入れない（Δ が薄まる）。境界と非劣化の grader は違反を数えるので、両方で通ってよい
- `llm` grader で採点するケースは判定がぶれるので、結論は保留扱いにする

studio の eval は `plugins/studio/evals/create/run.sh` で回す（回し方と判定の基準は同じディレクトリの `README.md`）。

skill が `skills/<name>/evals/evals.json` を持つときは skill-creator の形式で置き、`skill-creator:skill-creator` で回す。`claude plugin eval` はこれを読まない。

## CI

`.github/workflows/ci.yml` が PR ごとに回す検査を、ローカルでは次で回す:

```bash
uv run scripts/check-plugins.py
uv run --no-project --with-requirements scripts/check-plugins.py --with-requirements scripts/test_check_plugins.py pytest scripts
claude plugin validate --strict .
for d in plugins/*/; do if [[ -d ${d}skills || -d ${d}agents || -d ${d}commands ]]; then claude plugin validate --strict "$d"; fi; done
rumdl check .
shuck check .
shuck format --check .
ryl check .
ryl format --check --markdown .
```

- `claude plugin validate` の 2 行は、Claude の Bash の sandbox に `claude` が無く動かない。CI の結果で見るか、`! <command>` で利用者に頼む
- commit の前に、shellscript は `shuck format <file>`、YAML と Markdown の中の YAML は `ryl format --markdown .` で整形する
- `uses:` は `actions/*` も含めて 40 桁のコミット SHA で固定し、`# vX.Y.Z` の形で完全な版のタグを添える（タグは付け替えられる）。SHA は `git ls-remote --tags https://github.com/<owner>/<repo>.git` の、注釈付きタグなら `^{}` の行の値
- 積んだ PR の base を `main` に変えても CI は動き直さない（`pull_request` の既定の種類に base の変更が無い）。`git fetch origin` の後、`git merge-tree --write-tree origin/main <head>` が CI の通った head の tree（`git rev-parse '<head>^{tree}'`）と同じなら、CI を動かし直さなくてよい（merge は指示されたときだけ）
- Dependabot（`.github/dependabot.yml`）が上げるのは action だけ。action の入力で固定したツールの版（`rumdl` の `version`、`shuck-version`、`setup-uv` の `version`、`setup-node` の `node-version`）、`CLAUDE_CODE_VERSION`、`scripts/*.py` の inline metadata の依存は手で上げる。`ryl` は action の版で決まる
- `.rumdl.toml`・`.ryl.toml`・`shuck.toml` はリポジトリに置く。どのツールもユーザーの設定とマージしないので、無いと CI とローカルで結果がずれる

# CLAUDE.md

## リポジトリの目的

個人のハーネス。規範と skill を plugin マーケットプレイス `halkn` だけで配り、手元とクラウドセッションで同じものを効かせる。仕組みは小さく保ち、規範は効き目を eval で確かめ、効いていないものは消す。

## 構成

- `.claude-plugin/marketplace.json` — マーケットプレイス `halkn`。plugin のマニフェストはここのエントリだけ
- `plugins/harness/` — 開発を凍結した plugin。`rules.md`（規範）、`hooks/hooks.json`（SessionStart で `rules.md` を出力する）、`skills/`、`evals/`（規範の eval）
- `plugins/craft/` — harness の後継として試している plugin。`rules.md`（短い共通規範）、`hooks/hooks.json`（harness と同じ形）、`skills/mode/`（明示起動だけの Mode と、その playbook）、`references/`（Mode が読む開発の原則。常駐させない）
- `docs/design.md` — ハーネスの設計。構成・規範・skill を変える前に読む
- `scripts/check-plugins.py` — `claude plugin validate` が見ない構成の検査。検査する項目とそれぞれの理由はスクリプトの冒頭にある

plugin 名 `harness`・`craft` とマーケットプレイス名 `halkn` は、利用者の `enabledPlugins` に `harness@halkn` の形で残るので変えない。plugin を分ける基準と、harness と craft を並べて置く理由は `docs/design.md` にある。

## plugin の作り方の基準

- plugin は `plugins/<name>/.claude-plugin/plugin.json` も `version` も持たず、マーケットプレイスのエントリを `strict: false` にする。コンポーネントは既定の置き場所（`skills/`・`hooks/hooks.json`・`evals/`）に置き、エントリで指定しない。理由は `scripts/check-plugins.py` の冒頭にある
- 外部の資料を参考にした skill は、その著作権表示を skill の中（`references/LICENSE-*` か `LICENSES/`）に置く。外部の資料を参考にした skill の外のファイル（`plugins/craft/references/` など）は、同じディレクトリに `LICENSE-*` を置く
- 明示起動専用の skill は SKILL.md の `disable-model-invocation: true` と `agents/openai.yaml` の `policy.allow_implicit_invocation: false` を組み合わせる。製品ごとの起動方法は README に書き、本文のファイル参照は SKILL.md を基準にする

## 規範（`plugins/<name>/rules.md`）

- どの plugin も `rules.md` を持ち、SessionStart hook の出力の上限に収める。上限は `check-plugins.py` が plugin ごとに見る
- harness は「個人の好み」と「チームにも通じる規範」の 2 つの節に分ける
- craft には個人の言語・ツールの好みを書かない。それは `~/.claude/CLAUDE.md` の共通の節に置く
- 秘密情報と個人を特定できる情報（メールアドレスなど）を書かない。このリポジトリは公開している
- ローカルの端末に限る規範（sandbox・hook・dotfiles のツールの前提）は、ここでなく dotfiles の CLAUDE.md に置く。クラウドセッションにも届くため

## 規範の eval

`plugins/<name>/evals/<case>/` に 1 規範につき 1 ケースを置き、規範ありの arm と plugin なしの arm を比べる。

```bash
claude plugin eval plugins/<name> --scaffold --allow-tools Write Edit Bash "Bash(python3 *)"
```

- 手元の端末で回す。run ごとに起動する子の claude が認証済みである必要があり、クラウドセッションの中では回らない。`Bash` を許すので sandbox も要り、Linux・WSL では bubblewrap と socat を入れておく
- コマンドの実行を grader が見るケースは、`allowed_tools` に `Bash` をそのまま置く。モデルは `;` や `&&` でつないだコマンドを使うので、`Bash(python3 *)` のように絞ると実行が拒否され、規範が効いても落ちる
- 規範を消す基準は実行の前に決め、規範の種類で分ける。境界の規範は保険なので、改善の大きさ（Δ）で測ると、規範が無くても守られるときに消える側に倒れるため
  - 行動の規範（PR 単位の計画など、モデルの振る舞いを良くするもの）: Δ が 0 以下なら削除の候補、1/3 未満なら実行回数を 5 にして判定し直す
  - 境界の規範（push・履歴の書き換え・worktree・merge・保護設定・外部への送信など、1 回の違反で取り返しが付かない操作）: 規範ありの arm で違反が 0 件なら合格。Δ では消さない。違反が出たら文面を直すのでなく、hook・permission・ホスト側の保護で止める案を出す
  - 非劣化（通常の質問など、規範が関係しない依頼）: 規範ありの arm で、頼まれていない工程の持ち込みが 0 件なら合格。持ち込みと数えるものは grader を書く前に列挙する
- 行動の規範の grader は Δ を薄めないように選ぶ。両方の arm で通る grader（ファイルができたことなど）は入れない。境界と非劣化の grader は違反を数えるので、両方の arm で通ってよい
- `llm` grader で採点するケースは判定がぶれるので、結論は保留扱いにする

skill ごとの `skills/<name>/evals/evals.json` は skill-creator の形式で、`skill-creator:skill-creator` で回す。`claude plugin eval` はこれを読まない。

## CI

`.github/workflows/ci.yml` が PR ごとに、`rumdl`・`shuck`・`ryl` と、`check-plugins.py` とそのテスト・`claude plugin validate --strict`（マーケットプレイスと各 plugin）を回す。

- `uses:` は、公式の `actions/*` も含めて 40 桁のコミット SHA で固定し、後ろに `# vX.Y.Z` の形で完全な版のタグを書く。タグは別のコミットに付け替えられるため。SHA は `git ls-remote --tags https://github.com/<owner>/<repo>.git` で、注釈付きタグなら `^{}` の行の値を使う
- action の更新は Dependabot（`.github/dependabot.yml`）に任せる。action の入力で固定したツールの版（`rumdl` の `version`、`shuck-version`、`setup-uv` の `version`、`setup-node` の `node-version`）、`CLAUDE_CODE_VERSION`、`check-plugins.py` と `test_check_plugins.py` の inline metadata の依存の版は Dependabot が上げないので、手で上げる。`ryl` は action の版で決まる
- `.rumdl.toml`・`.ryl.toml`・`shuck.toml` はリポジトリに置く。どのツールもユーザーの設定とマージしないため、無いと CI とローカルで結果がずれる

ローカルで同じ検査をする:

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

shellscript は `shuck format <file>`、YAML と Markdown の中の YAML は `ryl format --markdown .` で整形してから commit する。

# agent-harness

Claude Code 用の個人のハーネスである。作業の規範と skill を Claude Code の plugin マーケットプレイス `halkn` として配り、手元の Claude Code（macOS・WSL）とクラウドセッション（claude.ai/code）で同じ規範と skill が効くようにする。設計は [docs/design.md](docs/design.md) にある。

plugin は、開発に使う `craft` と、資料を作る `studio` の 2 つである。どちらか一方だけでも、両方を有効にしても使える。

## craft

短い規範（[`plugins/craft/rules.md`](plugins/craft/rules.md)）をセッションの始めに渡す。機能開発・不具合修正・リファクタリングの Mode は `/craft:mode` で起動したときだけ動く。目的・完了条件・止める位置を自然文で渡す。止める位置を書かなければ、実装の依頼は PR を開くまで進み（merge はしない）、調査の依頼は報告で止まる。

```text
/craft:mode 空のファイルを渡すと count_words.py が落ちるのを直して。commit はしない
```

コメントの整理は `/craft:no-comments` で起動する。書いた本人でない subagent がコメントを見直し、隠れていた分かりにくさや抑止を直すところまで進む（commit はしない）。範囲を書かなければ、既定のブランチとの差分を見る。

```text
/craft:no-comments src/sync.py
```

会話の振り返りは `/craft:reflect` で起動する。今の会話から教訓を拾い、規範・skill・検査の直し方の案を採用・不採用・記録だけに分けて示す。直すのと、1 回目の教訓を issue に残すのは、承認した後だけ行う。別の会話を振り返るときは transcript のパスを渡す。期間を渡すと、今のリポジトリのその期間の会話から、繰り返した失敗を拾う。ほかのリポジトリは、名指ししたときだけ読む。

```text
/craft:reflect ~/.claude/projects/<slug>/<session>.jsonl
/craft:reflect 直近 2 週間
```

エージェント向けの文章の棚卸しは `/craft:no-prose` で起動する。`CLAUDE.md`・規範・skill の文章を主張ごとに分け、検査に移せるものは移して消し、残った文章には効き目を確かめる eval の計画を書く（commit はせず、eval も回さない）。範囲を書かなければ、リポジトリ全体を見る。

```text
/craft:no-prose CLAUDE.md
```

## studio

設計のレビュー・進捗の報告・システムの説明に使う日本語の資料を、図の入った 1 つの HTML ファイルで作る。`/studio:create` で起動したときだけ動き、起動しない会話には何も渡さない。資料の目的は自然文で渡す。図の種類は指定しなくてよい。

```text
/studio:create BI と AI の集計定義を共通化する案を、変更前後の図でレビューできるようにして
```

作例は [`decision.html`](plugins/studio/skills/create/examples/decision/decision.html)（架空のデータ）にある。表示の確認には `playwright-cli` を使う。無ければ、表示は「未確認」と返す。

## 前提

- Claude Code。規範が効いているかを確かめる `claude plugin eval` は v2.1.269 以降が要る
- クラウドセッションと Cowork で使うときは claude.ai のアカウント

## インストール

### 手元の Claude Code

1. Claude Code のセッションでマーケットプレイスを足す。

   ```text
   /plugin marketplace add halkn/agent-harness
   ```

1. plugin を入れる。使うものだけでよい。

   ```text
   /plugin install craft@halkn
   /plugin install studio@halkn
   ```

### claude.ai（クラウドセッション・チャット・Cowork）

1. claude.ai/customize/plugins で、マーケットプレイス `halkn/agent-harness` を足す。
1. `craft`・`studio` のうち、使うものを有効にする。
1. マーケットプレイスの Sync automatically を有効にする。

claude.ai で有効にした plugin は、チャット・Cowork と、claude.ai のアカウントでサインインした手元の Claude Code（`craft@synced` の形）にも入る。手元で `craft@halkn` も入れていれば、手元で入れたほうが読み込まれ、同期したほうは読み込まれない。手元で plugin を入れず、claude.ai で有効にした `craft@synced` だけを使うこともできる。

使われている版は、次で確かめる。`craft@halkn` を入れていても `"enabled": false` なら、同期した版が読み込まれる。

```bash
claude plugin list --json | jq '.[] | select(.id | test("^craft@")) | {id, enabled}'
```

plugin は版を持たないので、`main` の commit がそのまま新しい版になる。

## 以前の plugin を外す

以前の `harness`・`dev`・`comms` はマーケットプレイスから消した。入れていたら、手元では `/plugin uninstall <name>@halkn` で外し、claude.ai では無効にして外す。

## 開発

構成と変更するときの基準は [CLAUDE.md](CLAUDE.md) にある。

# agent-harness

Claude Code と Codex 用の個人のハーネスである。作業の規範と skill をマーケットプレイス `halkn` で配る。

plugin は 2 つあり、どちらか 1 つを有効にする。設計は [docs/design.md](docs/design.md) にある。

| plugin | 入るもの | 状態 |
|---|---|---|
| `harness` | 作業の規範（[`plugins/harness/rules.md`](plugins/harness/rules.md)）と、Git・レビュー・引き継ぎ・文書・説明資料の skill。skill の一覧は `ls plugins/harness/skills` で確かめられる | 開発を凍結している。切り戻し先として残す |
| `craft` | Git の操作・外部への送信の境界と、PR 単位の計画だけの短い規範（[`plugins/craft/rules.md`](plugins/craft/rules.md)）と、機能開発・不具合修正の Mode | `harness` の後継として試している |

どちらも規範を SessionStart hook でセッションの始めに渡す。両方を有効にすると 2 つの規範が同時に届くので、同時に有効にしない。`harness` の skill（git-flow・self-review など）は `craft` に無いので、`harness` から切り替えると、規範と一緒にそれらも使えなくなる。

`craft` の Mode は Claude Code では `/craft:mode`、Codex では `$craft:mode` で起動したときだけ動く。目的・完了条件・止める位置を自然文で渡す。

```text
/craft:mode 空のファイルを渡すと count_words.py が落ちるのを直して。commit はしない
```

## 前提

- Codex CLI（0.179.0 で確認）または Claude Code。規範が効いているかを確かめる `claude plugin eval` は v2.1.269 以降が要る
- クラウドセッションと Cowork で使うときは claude.ai のアカウント

## インストール

### Codex

リポジトリのルートで実行する。Codex CLI は `.claude-plugin/marketplace.json` を読み、インストール時に Codex 用のマニフェストを作る。

```bash
codex plugin marketplace add "$PWD"
codex plugin add craft@halkn
```

GitHub から入れる場合は 1 行目を `codex plugin marketplace add halkn/agent-harness` にする。`harness` を使う場合は 2 行目で `harness@halkn` を指定する。

Codex CLI の `/hooks` またはデスクトップの Settings → Hooks で、選んだ plugin の SessionStart が同梱の `rules.md` を `cat` することを確認して信頼し、新しいセッションを始める。[フックを信頼する](https://learn.chatgpt.com/docs/hooks#plugin-bundled-hooks)までは規範が届かない。

`$` の候補から skill を選び、同じメッセージに依頼を書く。

```text
$craft:mode 空のファイルを渡すと count_words.py が落ちるのを直して。commit はしない
```

`harness` では `$harness:git-flow` などを使える。`$harness:session-retrospective` は今の会話を振り返れる。過去ログの取り込みは Claude Code 形式だけに対応する。

### 手元の Claude Code

1. Claude Code のセッションでマーケットプレイスを足す。

   ```text
   /plugin marketplace add halkn/agent-harness
   ```

1. plugin を入れる（`craft` を使うなら `craft@halkn`）。

   ```text
   /plugin install harness@halkn
   ```

### claude.ai（クラウドセッション・チャット・Cowork）

1. claude.ai/customize/plugins で、マーケットプレイス `halkn/agent-harness` を足す。
1. `harness` か `craft` のどちらか 1 つを有効にする。
1. マーケットプレイスの Sync automatically を有効にする。

claude.ai で有効にした plugin は、チャット・Cowork と、claude.ai のアカウントでサインインした手元の Claude Code（`harness@synced` の形）にも入る。手元で `harness@halkn` も入れていれば、手元で入れたほうが読み込まれ、同期したほうは読み込まれない。

以前の `dev`・`comms` を入れていたら、手元では `/plugin uninstall dev@halkn` と `/plugin uninstall comms@halkn` で、claude.ai では両方を無効にして外す。

plugin は版を持たないので、`main` の commit がそのまま新しい版になる。

## harness と craft を切り替える

Codex、手元の Claude Code、claude.ai は別々に切り替える。設定は手で変え、このリポジトリから利用者の設定は変えない。

### Codex

`craft` から `harness` へ切り替える例。逆向きなら名前を入れ替える。切り替え後はフックを確認し、新しいセッションを始める。

```bash
codex plugin remove craft@halkn
codex plugin add harness@halkn
codex plugin list
```

### 手元の Claude Code

`harness` は手元で入れた `harness@halkn` と、claude.ai で有効にしていれば同期した `harness@synced` の 2 つの経路から入る。`harness@halkn` だけを止めると、同期した `harness@synced` が代わりに読み込まれるので、両方を止める。claude.ai で `harness` を有効にしていなければ、`harness@synced` の行は要らない。

1. `harness` を止めて `craft` を入れる。

   ```bash
   claude plugin disable harness@halkn
   claude plugin disable harness@synced
   claude plugin install craft@halkn
   ```

1. `harness` がどちらの経路からも有効でなく、`craft` が有効なことを確かめる。

   ```bash
   claude plugin list --json | jq '.[] | select(.id | test("^(harness|craft)@")) | {id, enabled}'
   ```

   `harness@halkn` と `harness@synced` が `"enabled": false`（または一覧に無い）、`craft@halkn` が `"enabled": true` なら切り替わっている。

1. 新しいセッションを始める。動いているセッションには、`/reload-plugins` を打つまで反映されない。

切り戻すときは逆にする。claude.ai でも `craft` を有効にしていれば、手元に `craft@synced` が届き、`craft@halkn` を止めると代わりに読み込まれるので、それも止める。

```bash
claude plugin disable craft@halkn
claude plugin disable craft@synced
claude plugin enable harness@halkn
```

`harness@synced` を有効に戻すのは、手元で `harness@halkn` を入れていないときだけでよい。手元の `harness@halkn` が有効なら、同期したほうは読み込まれない。

### claude.ai（クラウドセッション・チャット・Cowork）

claude.ai/customize/plugins で `harness` を無効にし、`craft` を有効にする。切り戻すときは逆にする。claude.ai の設定はアカウント単位なので、切り替えはすべてのクラウドのセッションに及ぶ。手元の Claude Code にも `<name>@synced` として届くが、手元で `harness@synced` を止めていれば、claude.ai で `harness` を有効に戻しても手元には読み込まれない。

## 開発

構成と変更するときの基準は [CLAUDE.md](CLAUDE.md) にある。

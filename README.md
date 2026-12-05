# agent-harness

Claude Code 用の個人のハーネスである。開発の規範と skill を Claude Code の plugin マーケットプレイス `halkn` として配り、手元の Claude Code（macOS・WSL）とクラウドセッション（claude.ai/code）で同じ規範と skill が効くようにする。

| plugin | 入るもの |
|---|---|
| `dev` | 開発の規範（[`plugins/dev/rules.md`](plugins/dev/rules.md)。SessionStart hook がセッションの始めに渡す）と、Git・レビュー・引き継ぎ・文書の skill |
| `comms` | 勉強会の資料・報告・説明など、人に伝える資料を作る skill |

skill の一覧は `ls plugins/*/skills` で確かめられる。

## 前提

- Claude Code。規範が効いているかを確かめる `claude plugin eval` は v2.1.269 以降が要る
- クラウドセッションと Cowork で使うときは claude.ai のアカウント

## インストール

### 手元の Claude Code

1. Claude Code のセッションでマーケットプレイスを足す。

   ```text
   /plugin marketplace add halkn/agent-harness
   ```

1. plugin を入れる。

   ```text
   /plugin install dev@halkn
   /plugin install comms@halkn
   ```

### claude.ai（クラウドセッション・チャット・Cowork）

1. claude.ai/customize/plugins で、マーケットプレイス `halkn/agent-harness` を足す。
1. `dev` と `comms` を有効にする。
1. マーケットプレイスの Sync automatically を有効にする。

claude.ai で有効にした plugin は、チャット・Cowork と、claude.ai のアカウントでサインインした手元の Claude Code（`dev@synced` の形）にも入る。手元で `dev@halkn` も入れていれば、手元で入れたほうが読み込まれ、同期したほうは読み込まれない。

plugin は版を持たないので、`main` の commit がそのまま新しい版になる。

## 開発

構成と変更するときの基準は [CLAUDE.md](CLAUDE.md) にある。

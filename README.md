# agent-harness

Claude Code 用の個人のハーネスである。開発の規範と skill を Claude Code の plugin マーケットプレイス `halkn` として配り、手元の Claude Code（macOS・WSL）とクラウドセッション（claude.ai/code）で同じ規範と skill が効くようにする。

plugin は `harness` の 1 つで、作業の規範（[`plugins/harness/rules.md`](plugins/harness/rules.md)。SessionStart hook がセッションの始めに渡す）と、Git・レビュー・引き継ぎ・文書・説明資料の skill が入る。skill の一覧は `ls plugins/harness/skills` で確かめられる。設計は [docs/design.md](docs/design.md) にある。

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
   /plugin install harness@halkn
   ```

### claude.ai（クラウドセッション・チャット・Cowork）

1. claude.ai/customize/plugins で、マーケットプレイス `halkn/agent-harness` を足す。
1. `harness` を有効にする。
1. マーケットプレイスの Sync automatically を有効にする。

claude.ai で有効にした plugin は、チャット・Cowork と、claude.ai のアカウントでサインインした手元の Claude Code（`harness@synced` の形）にも入る。手元で `harness@halkn` も入れていれば、手元で入れたほうが読み込まれ、同期したほうは読み込まれない。

以前の `dev`・`comms` を入れていたら、手元では `/plugin uninstall dev@halkn` と `/plugin uninstall comms@halkn` で、claude.ai では両方を無効にして外す。

plugin は版を持たないので、`main` の commit がそのまま新しい版になる。

## 開発

構成と変更するときの基準は [CLAUDE.md](CLAUDE.md) にある。

---
name: mode
license: MIT
description: 目的と完了条件を受け取り、機能開発か不具合修正の工程を選んで進め、完了条件ごとに確かめた結果を返す。利用者が /craft:mode で起動したときだけ使う。
disable-model-invocation: true
---

# Mode

利用者は目的・完了条件・止める位置を自然文で渡す。Mode は工程を選び、依頼された範囲で止まり、実際に確かめた結果を返す。

## 始めに

1. 開発の原則 `${CLAUDE_PLUGIN_ROOT}/references/development-principles.md` を読む。以後、場面が来たらその原則を当てる
2. 依頼から目的・完了条件・止める位置を書き出す。Issue があれば読み、書かれた後のコードの変化と照らす。完了条件が依頼に無ければ、確かめられる形で自分で置き、そう書く
3. 工程を選び、その playbook を読む
   - 新しい振る舞いを足す・変える: `${CLAUDE_SKILL_DIR}/references/feature.md`
   - 期待と違う振る舞いを直す: `${CLAUDE_SKILL_DIR}/references/bug-fix.md`
   - どちらでもない（調べるだけ・説明だけ）: playbook は読まず、調べた結果を返して止まる

## 止める位置

- 利用者が止める位置を言っていれば、そこで止まる
- 「調べて」「原因を見て」だけの依頼は、調べた結果を返して止まる。ファイルを変えない
- 実装を頼まれても、commit・push・PR 作成・外部への投稿は、依頼に含まれるときだけ行う
- 結果を返したら Mode の依頼は終わる。続く別の依頼に、この依頼で受けた範囲を持ち越さない

## subagent に渡すとき

subagent への指示の最初に、開発の原則のファイルの絶対パス（`${CLAUDE_PLUGIN_ROOT}` を展開したもの）と「最初に読む」ことを書く。subagent には Mode が届かないので、止める位置も指示に書く。

## 返すもの

- 完了条件ごとに、確かめた方法と観測した結果（コマンド・終了コード・出力・diff）
- 確かめられなかった完了条件と、その理由・代わりに確かめたこと。確かめていないものを成功と書かない
- 選んだ設計とその理由（設計を比べたとき）
- 利用者が決めることがあれば、最後に 1 つにまとめる

---

工程の組み立ては pstack の poteto-mode と playbook（Copyright (c) 2026 Lauren Tan. MIT License、全文は [LICENSE-pstack](references/LICENSE-pstack)）を参考にした。

---
name: create
license: MIT
description: 設計のレビュー・進捗の報告・システムの説明に使う日本語の資料を、図の入った 1 つの HTML ファイルで作る。/studio:create で明示的に起動したときだけ使う。
disable-model-invocation: true
---

# studio Create

下の「依頼」から、オフラインで読める HTML を 1 ファイル作る。資料を書くところまでで、commit・push・公開はしない。

## 1. 目的と元資料を決める

依頼から読者と、読んだ後にすることを読み取り、目的を 1 つ選ぶ。利用者に目的の名前や図の種類を選ばせない。

| 目的 | 読んだ後にすること | 先頭に置くもの |
|---|---|---|
| brief | 短時間で把握する | 要点 |
| decision | 案を判断する | 決めてほしいこと、推す案、案の比較 |
| report | 進捗や結果を知る | 計画との差、判断が必要なこと |
| article | 背景から理解する | 問いと答え |
| explorer | 全体から詳細へたどる | 全体像 |
| reference | 必要な項目を引く | 項目の一覧 |
| guide | 作業を終える | 前提と手順 |

出力先の指定が無ければ、作業ディレクトリに内容を表す英小文字の名前で置く。同じ名前のファイルがあれば別の名前にする。

## 2. 事実を集める

元資料（渡されたファイル・コード・会話）を読み、使う数値・名前・関係を拾う。

- 元資料に無い数値・費用・期日・構成要素を補わない。判断に要るのに無いものは「未確認」として資料に書く
- 説明のための例は「例」と書いて、事実と分ける
- 自分の推測や推奨は、元資料の事実と分けて書く

## 3. 書く

1. `${CLAUDE_SKILL_DIR}/DESIGN.md` と `${CLAUDE_SKILL_DIR}/assets/base.css` を読む。図を描くなら `${CLAUDE_SKILL_DIR}/references/diagrams.md` も読む。変更前後の図を描くなら、書き方の見本として `${CLAUDE_SKILL_DIR}/examples/decision/decision.html` を読む。見本の内容は使わない。
2. `base.css` の全文を `<style>` に入れ、足りない分だけを後ろに足す。スクリプト・フォント・画像・CSS を外から読み込まない。

## 4. 確かめる

1. 資料の数値・名前・図の要素と矢印を、1 つずつ元資料と突き合わせ、合わないものを直す。

2. 表示を確かめる。

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/check-display.py" <作った HTML>
   ```

   - 終了コード 0: 360px・1280px の幅とライト・ダークで、横にはみ出していない
   - 終了コード 1: はみ出した要素が出る。直して回し直す
   - 終了コード 3 か、スクリプトを起動できない: 表示は「未確認」。ブラウザを入れたり、制限を外したりしない

## 返答

作ったファイルのパス、選んだ目的、元資料に無くて「未確認」と書いたこと、表示の確認の結果（未確認なら理由）。

## 依頼

$ARGUMENTS

---

見出しとグリッドは Swiss Style、情報の密度は Carbon Design System（Copyright 2015 IBM Corp. Apache-2.0、[LICENSE-carbon](references/LICENSE-carbon)）、目次と表は Primer（Copyright (c) 2021 GitHub Inc. MIT、[LICENSE-primer](references/LICENSE-primer)）、変更前後の図は Diagram Design（Copyright (c) 2025 Cathryn Lavery. MIT、[LICENSE-diagram-design](references/LICENSE-diagram-design)）の考え方を参考にした。コードと素材は写していない。

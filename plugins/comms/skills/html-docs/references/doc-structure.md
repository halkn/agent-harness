# 資料の構成と型

資料の種類を決め、節をどの順に並べるかを決めるときに読む。図の形と図に書くことは `figure-choice.md`、見た目は `SKILL.md` と `assets/base.css` に従う。

## どの資料にも共通の決まり

1. **冒頭に要点を置く**：`.summary` の枠に、結論と「この資料で決めたいこと」または「伝えたいこと」を3行以内で書く。読み手は最初の数行で読み進めるかを決め、途中で読むのをやめることもあるためである（BLUF、逆ピラミッド）。
2. **読み手の問いに答える順に節を並べる**：導入は状況・問題・問い・答えの順にし、そのあとに答えを支える根拠を2〜4つ並べる。結論から根拠へ下りる形にすると、読み手は結論を持ったまま根拠を読める（ピラミッド原則、SCQA）。
3. **1節1話題にし、見出しで中身が分かるようにする**：1つの節には1つの話題だけを入れ、見出しはその節の論点が分かる名詞句にする。見出しだけを拾い読みしても、資料の流れが分かるようにするためである（Information Mapping）。見出しの書き方の細部は `figure-choice.md` の「基本の進め方」に従う。
4. **専門用語は先に説明する**：用語は初めて出る前に1行で説明するか、用語の節を前に置く。読み手の業務の言葉に言い換えられるなら言い換える。用語を知らないまま本文を読むと、読み手は用語の意味と本文の主張を同時に追うことになる（Mayer の pretraining、公用文作成の考え方）。
5. **読み手が判断に使うものだけを本文に置く**：細部は後ろの節か付録に回し、本文からリンクする。関係の無い情報が混ざると、要る情報が見つけにくくなる（ISO 24495-1 の「関係がある」、PMI）。
6. **決まったこと・未決のこと・お願いを見た目で区別する**：状態は `.badge` で、お願いは `.note` で示し、お願いには期日を付ける。読み手がすべきことを本文に埋もれさせないためである（PMI）。
7. **出す前に読み返す**：ISO 24495-1 の4原則で確かめる。読み手に関係があるか、見つけられるか、分かるか、使えるか。

## 型を選ぶ

依頼に合う型があれば、その節の並びを出発点にする。どの型にも合わない資料は、上の共通の決まりだけで組む。型の節は、内容が無ければ省いてよい。節を足すときは、読み手の問いに答える順を崩さない位置に入れる。

| 型 | 読み手 | 読み手に求めること |
|---|---|---|
| ユースケースの打ち合わせ資料 | 事業部の担当者 | ユースケースと範囲に合意し、決めたいことを決める |
| サービスの説明・普及資料 | 部内の利用者候補 | 自分の業務に使えると分かり、使い始める |
| 業務報告資料 | 上長・関係部署 | 状況をつかみ、お願いに応える・判断する |

業務報告資料の節は PMI の状況報告に沿う。ほかの2つの節の並びは、下の出所をもとにこの skill で整理したものである。

### ユースケースの打ち合わせ資料

1. この打ち合わせで決めたいこと（`.summary`）
2. 今の業務と困りごと（状況と問題。業務の流れの図）
3. ユースケース：誰が、何の判断に、どのデータを使うか（`.cards` に1ユースケース1枚）
4. 対象にすること・しないこと（表）
5. 要るデータと元のシステム（データの流れの図）
6. 用語（事業部と開発で同じ意味に使う言葉。表）
7. 決めたいことの選択肢と推奨、次の一歩

### サービスの説明・普及資料

1. このサービスで何ができるか（1文と効果。`.summary`）
2. 誰が何に使えるか（利用場面を2〜3つ。`.cards`）
3. 仕組みの全体像（構成の図。四角は6つまで）
4. 使い始めるまでの流れ（申請・権限・最初の操作。番号付きの手順）
5. 事例（使った部署と効果）
6. できないこと・よくある質問
7. 問い合わせ先と詳しい資料

仕組みの説明（3）と使い始める手順（4）は節を分ける。理解するための文章と作業するための手順は、読み手が読む場面が違うためである（Diátaxis）。

### 業務報告資料

1. 全体の状況と要点（順調・注意・遅れを `.badge` の色と文字で示す。`.summary`）
2. 前回からの成果（目標に効いたものだけ）
3. 指標の予定と実績（グラフ）
4. リスクと課題（打った手と提案。`.note-warn`・`.note-err`）
5. お願いしたいこと・判断してほしいこと（期日付き）
6. 次の予定
7. 詳細へのリンク

## 出所

- BLUF：米陸軍 AR 25-50 由来。[BLUF (communication) - Wikipedia](https://en.wikipedia.org/wiki/BLUF_(communication))
- ピラミッド原則・SCQA（Barbara Minto）：[Business paper using the Minto approach - Monash University](https://www.monash.edu/student-academic-success/excel-at-writing/how-to-write/business-paper-using-the-minto-approach)
- 逆ピラミッド：[Inverted Pyramid - Nielsen Norman Group](https://www.nngroup.com/articles/inverted-pyramid/)、[Inverted pyramid structure - Australian Government Style Manual](https://www.stylemanual.gov.au/structuring-content/types-structure/inverted-pyramid-structure)
- Information Mapping（Robert Horn）：[Structured writing - Wikipedia](https://en.wikipedia.org/wiki/Structured_writing)
- ISO 24495-1 平易な言葉：[The ISO plain language standard - Government of Canada](https://our-languages.canada.ca/en/blogue-blog/iso-langage-simple-plain-language-eng)
- 公用文作成の考え方（文化審議会建議、2022年）：[文化庁](https://www.bunka.go.jp/koho_hodo_oshirase/hodohappyo/93650001.html)
- Diátaxis：[Diátaxis in five minutes](https://www.diataxis.fr/start-here/)
- 状況報告：[Anatomy of a highly effective status report - PMI](https://www.pmi.org/learning/library/anatomy-highly-effective-status-report-2198)
- 対象にする・しない：[Lean Inception - martinfowler.com](https://www.martinfowler.com/articles/lean-inception)
- 利用者とユースケース・共通の用語：[Data Product Canvas - Data Mesh Architecture](https://datamesh-architecture.com/data-product-canvas)
- pretraining（Richard Mayer のマルチメディア学習の原則）：`SKILL.md` の「説明の構成」と同じ出所

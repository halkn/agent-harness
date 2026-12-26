# 資料の見た目と構成

見た目は 1 つだけ持つ。読者や目的でテーマを変えず、情報の密度と構成を変える。

## 本文

- 章に番号を付け（`.num`）、判断する箇所を番号で指せるようにする。3 章以上なら目次（`.toc`）を置く
- 冒頭の `.lead` に、読者が最初に知るべきことを書く。decision なら、決めてほしいことと推す案
- 選択肢や設定値の違いは表にする。広い表は `.table` で包み、ページ全体を横に動かさない
- 色と余白は `base.css` の変数と 4px 刻みを使う。色を直接書くと、ダーク表示で読めなくなる
- 強調色（`--accent`）は、リンクと、図の中の主役だけに使う

## 骨組み

```html
<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>…</title>
<style>/* base.css の全文 */</style>
</head>
<body>
<div class="page">
  <header><h1>…</h1><p class="meta">対象・日付・出典</p></header>
  <nav class="toc" aria-label="目次"><ol><li><a href="#s1">1 …</a></li></ol></nav>
  <main>
    <section id="s1"><h2><span class="num">1</span>…</h2>…</section>
  </main>
</div>
</body>
</html>
```

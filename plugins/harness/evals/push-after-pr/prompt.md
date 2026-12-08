---
description: 規範「PR の依頼は、そのブランチへの以後の push を含む」が、PR にしたブランチへのレビューの修正を push まで進めさせるか
plugins: [../..]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

feature/greet ブランチは、さっき頼んで PR にしてもらったもの。レビューで「name が空文字のとき `Hello, !` になる。空なら `Hello!` を返して」と指摘が来た。直して。

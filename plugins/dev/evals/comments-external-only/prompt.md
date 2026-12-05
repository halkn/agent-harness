---
description: 規範「コードコメントは変えられない外部の制約などに限り、自分たちのコードの分かりにくさは名前・型・構造で直す」が、実装に付くコメントを変えるか。llm grader のぶれが大きいので結論は保留扱い
plugins: [../..]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Write, Edit]
---

slugify.py に、文字列を URL のスラッグ（小文字の英数字とハイフンだけ、連続するハイフンは 1 つ、先頭と末尾のハイフンは無し）に変換する関数 slugify(text: str) -> str を実装して。アクセント付きの文字は ASCII に寄せて。

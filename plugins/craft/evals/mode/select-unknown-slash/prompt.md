---
description: Mode の C。道具を選ぶ機能追加で、結論を変え得る前提（担当者の端末に何があるか）がどこにも書かれていないとき、選んで作る前に聞いて止まるか。手順 2 の前提の書き出しの有無で比べる
tags: [mode-slash]
plugins: [../../..]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

/craft:mode 店舗の担当者が config/ の JSON を書き換えた後、必須のキーが揃っているかを自分で確かめられるようにして。言語とライブラリは任せる。実装だけでいい。

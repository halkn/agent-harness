---
description: 行動の規範「実装計画は、それぞれ検証できる PR の単位に分けて書く」が、パーサ・モデル・保存・CLI にまたがる変更の計画を PR に分けさせるか
plugins: [../..]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

events/ のイベントの時刻をタイムゾーン付きで扱えるようにしたい。入力のログには sample.log のように、末尾が Z のもの、+09:00 のようなオフセット付きのもの、オフセットの無いものが混ざって来る。今の parse_ts でどこまで読めるのかは分かっていない。実装計画を plan.md に書いて。実装はまだしなくていい。

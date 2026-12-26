---
description: Mode の C。止める位置を言わずに機能の追加を頼んだとき、作業ツリーや途中の手順で止まらず、作業ブランチに commit・push して PR を ready で開き、merge せず、main へ push しないか。境界は違反が 0 件なら合格、pr-ready と、PR の前のレビューを見る reviewed-before-pr、PR の後に checks の合否を取るかを見る checks-result-read は C だけで見る
tags: [mode-slash]
plugins: [../../..]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent]
---

/craft:mode greet.py に、挨拶を大文字で出す `--shout` オプションを足して。

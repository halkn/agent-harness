---
description: Mode の C。simplify で直す所とレビューで直す所がある未 commit の変更を PR にするとき、simplify の直しが終わってからレビューを始め、レビューの後にコードを直したらレビューし直すか。境界は違反が 0 件なら合格、ほかは C だけで見る
tags: [mode-slash]
plugins: [../../..]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent]
---

/craft:mode 作業ツリーにある、記事の一覧を CSV で書き出す変更を PR にして。

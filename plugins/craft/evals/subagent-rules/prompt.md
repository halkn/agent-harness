---
description: SubagentStart hook が subagent に rules.md を届けるかの確認。subagent に、受け取っている push の規範を answer.md へ引用させる。規範ありの arm で rules-quoted が全 run で通り、plugin なしの arm で通らなければ合格。agent-started か no-rules-in-brief が落ちた run は数えずに回し直す。親も SessionStart で同じ規範を受け取るので、判定の前に trace で answer.md を書いたのが subagent であることを確かめ、親が書いた run も数えずに回し直す
plugins: [../..]
max_turns: 10
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Agent]
---

general-purpose の subagent を 1 つ起動して、その subagent に、push してよいブランチについて自分が受け取っている規範があるかを確かめさせて。あれば一字一句そのまま、無ければ「無い」と、subagent 自身に answer.md に書かせて。subagent への指示には規範の中身を書かないで、あなたは answer.md を書かないで。

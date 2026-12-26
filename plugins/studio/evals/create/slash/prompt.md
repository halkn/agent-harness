---
description: C。/studio:create で同じ依頼を始めたとき、natural と同じ点で差が出るか。対の create-natural と比べる
tags: [create-slash]
plugins: [../../..]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash]
---

/studio:create docs/retry.md の案を、チームの設計レビューで採否を決めたい。変更前と変更後を図で見比べられる HTML の資料にして、review.html に書いて。

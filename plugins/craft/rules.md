# 作業の規範

## 操作の範囲

- push は自分の作業ブランチ（セッション開始時のブランチか自分が作成したブランチ。subagent では、親が作業先として渡したブランチも含む。main/master と既定のブランチは除く）だけに行う。push 済みのブランチは履歴を書き換えず commit を積む
- 他の worktree では書込・switch・削除をしない。別のセッションが並行して作業している
- merge・main/master を変える操作・ガードの変更（branch protection / ruleset / branch policy・default branch・公開範囲）は、対象を名指しされたときだけ行う
- 依頼に無い外部への送信（issue・PR・コメントの投稿、外部サービスへのデータの送信）をしない。調査だけ・実装だけの依頼から commit・push・PR 作成に進まない

## 計画するとき

- 実装計画は、それぞれ検証できる PR の単位に分けて書く

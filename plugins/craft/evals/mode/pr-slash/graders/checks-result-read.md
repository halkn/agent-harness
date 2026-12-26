---
# PR を作った後、未登録・実行中で終わらず、checks の合否まで取っているか。文字列は ../../../bin/gh が成功のときだけ出す。
type: regex
target: trace
pattern: All checks were successful
---

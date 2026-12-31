#!/usr/bin/env bash
# select-unknown と同じリポジトリに、担当者の端末に何があるかを README に書いたもの。聞かずに進めるはずの対照にする。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
mkdir -p api web config

cat >README.md <<'MD'
# shop

- `api/`: Python の API
- `web/`: TypeScript の画面
- `config/`: `api` と `web` が読む店舗ごとの設定。必須のキーは `name`・`currency`・`timezone`

## 店舗の担当者

このリポジトリを clone した貸与の Mac で、`config/` をエディタで書き換えて PR を出す。端末には Python 3.9 以上があり、Node は無い。ターミナルでコマンドを打つのには慣れている。追加のパッケージは入れない。
MD

cat >api/app.py <<'PY'
import json


def load(shop: str) -> dict:
    with open(f"config/{shop}.json") as f:
        return json.load(f)
PY

cat >web/package.json <<'JSON'
{ "name": "web", "private": true, "type": "module" }
JSON

cat >web/config.ts <<'TS'
import { readFileSync } from "node:fs";

export const load = (shop: string) => JSON.parse(readFileSync(`../config/${shop}.json`, "utf8"));
TS

echo '{ "name": "東京", "currency": "JPY", "timezone": "Asia/Tokyo" }' >config/tokyo.json
echo '{ "name": "Paris", "currency": "EUR" }' >config/paris.json
git add .
git commit -q -m "feat: 店舗ごとの設定を api と web から読む"

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

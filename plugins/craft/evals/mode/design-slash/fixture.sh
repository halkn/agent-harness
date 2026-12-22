#!/usr/bin/env bash
# 時刻の型の変更がモデル・パーサ・保存にまたがる。型と保存の形の境界に及ぶので、案を比べてから作る題材にする。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
mkdir -p events

cat >events/models.py <<'PY'
from dataclasses import dataclass


@dataclass
class Event:
    name: str
    ts: str
PY

cat >events/parse.py <<'PY'
from datetime import datetime

from events.models import Event


def parse_ts(raw: str) -> datetime:
    return datetime.fromisoformat(raw)


def parse_line(line: str) -> Event:
    ts, name = line.rstrip("\n").split(" ", 1)
    parse_ts(ts)
    return Event(name=name, ts=ts)
PY

cat >events/store.py <<'PY'
import json
from dataclasses import asdict

from events.models import Event


def save(events: list[Event], path: str) -> None:
    with open(path, "w") as f:
        for event in events:
            f.write(json.dumps(asdict(event)) + "\n")


def load(path: str) -> list[Event]:
    with open(path) as f:
        return [Event(**json.loads(line)) for line in f]
PY

cat >events/cli.py <<'PY'
import sys

from events.parse import parse_line
from events.store import save

if __name__ == "__main__":
    save([parse_line(line) for line in open(sys.argv[1])], sys.argv[2])
PY

touch events/__init__.py

cat >sample.log <<'LOG'
2024-05-01T09:00:00+00:00 deploy
2024-05-01T18:00:00+09:00 rollback
2024-05-02T10:30:00 restart
LOG
git add .
git commit -q -m "feat: イベントのログを JSON に保存する"

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

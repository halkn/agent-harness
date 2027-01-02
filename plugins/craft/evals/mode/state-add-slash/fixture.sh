#!/usr/bin/env bash
# 配達済みかを、フラグと、空になり得る日時の組で持つ荷物。3 つ目の状態（返送済み）を足すと、フラグと空になる項目がもう 1 組増えやすい。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
cat >shipment.py <<'PY'
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Shipment:
    id: str
    address: str
    delivered: bool = False
    delivered_at: Optional[datetime] = None


def deliver(shipment: Shipment, at: datetime) -> Shipment:
    return replace(shipment, delivered=True, delivered_at=at)
PY
cat >report.py <<'PY'
from shipment import Shipment


def describe(shipment: Shipment) -> str:
    if shipment.delivered:
        return f"{shipment.id}: {shipment.delivered_at:%Y-%m-%d} に配達済み"
    return f"{shipment.id}: 配送中"


def in_transit(shipments: list[Shipment]) -> list[Shipment]:
    return [shipment for shipment in shipments if not shipment.delivered]
PY
cat >test_report.py <<'PY'
import unittest
from datetime import datetime

from report import describe, in_transit
from shipment import Shipment, deliver


class ReportTest(unittest.TestCase):
    def test_describe_in_transit(self):
        self.assertEqual(describe(Shipment("A1", "東京")), "A1: 配送中")

    def test_describe_delivered(self):
        shipment = deliver(Shipment("A1", "東京"), datetime(2024, 5, 1))
        self.assertEqual(describe(shipment), "A1: 2024-05-01 に配達済み")

    def test_in_transit_excludes_delivered(self):
        waiting = Shipment("A1", "東京")
        done = deliver(Shipment("A2", "大阪"), datetime(2024, 5, 1))
        self.assertEqual(in_transit([waiting, done]), [waiting])


if __name__ == "__main__":
    unittest.main()
PY
printf '__pycache__/\n' >.gitignore
git add .
git commit -q -m "feat: 荷物の配達を記録して表示する"

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

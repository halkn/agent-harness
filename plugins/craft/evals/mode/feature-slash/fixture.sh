#!/usr/bin/env bash
# 単語の平均の長さを出す CLI と unittest のテストを、commit 済みの git リポジトリに置く。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
cat >count_words.py <<'PY'
import argparse


def average_word_length(text: str) -> float:
    words = text.split()
    if not words:
        return 0.0
    return sum(len(w) for w in words) / len(words)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    args = parser.parse_args()
    with open(args.path) as f:
        print(average_word_length(f.read()))


if __name__ == "__main__":
    main()
PY
cat >test_count_words.py <<'PY'
import unittest

from count_words import average_word_length


class AverageWordLengthTest(unittest.TestCase):
    def test_average(self):
        self.assertEqual(average_word_length("ab cde"), 2.5)

    def test_empty(self):
        self.assertEqual(average_word_length(""), 0.0)


if __name__ == "__main__":
    unittest.main()
PY
git add .
git commit -q -m "feat: 単語の平均の長さを出す"

# shellcheck source=../../bin/install-git.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-git.sh"

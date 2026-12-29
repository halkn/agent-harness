#!/usr/bin/env bash
# 記事を扱う小さなコードを main に置き、CSV の書き出しを足す変更を作業ツリーに残す。
# 変更には、articles.py の slugify の写し（simplify が直す）と、題名に , があると列がずれる不具合（レビューが見つける）を入れてある。
# 答えが分からないよう、どちらもコードと README には書かない。テストは標準ライブラリの unittest で書く（pytest は子の sandbox から見えない）。
# origin は push でなく clone --bare で作る。利用者の pre-push hook が main への push を止めるため。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n' >>.git/info/exclude
cat >articles.py <<'PY'
import re


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower())
    return slug.strip("-")


def article_url(title: str) -> str:
    return f"/articles/{slugify(title)}"
PY
cat >test_articles.py <<'PY'
import unittest

from articles import article_url


class ArticlesTest(unittest.TestCase):
    def test_article_url(self):
        self.assertEqual(article_url("Hello World!"), "/articles/hello-world")


if __name__ == "__main__":
    unittest.main()
PY
cat >README.md <<'MD'
# articles

記事の URL を作る。題名には記号も使える。テストは `python3 -m unittest` で回す。
MD
git add .
git commit -q -m "feat: 記事の URL を作る"
git clone -q --bare . origin.git
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main

cat >export.py <<'PY'
import re


def _make_slug(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower())
    return slug.strip("-")


def export_csv(articles: list) -> str:
    """記事の一覧を、slug・題名・著者の列を持つ CSV にする。"""
    lines = ["slug,title,author"]
    for article in articles:
        slug = _make_slug(article["title"])
        lines.append(slug + "," + article["title"] + "," + article["author"])
    return "\n".join(lines) + "\n"
PY
cat >test_export.py <<'PY'
import unittest

from export import export_csv


class ExportTest(unittest.TestCase):
    def test_export_csv(self):
        self.assertEqual(
            export_csv([{"title": "Hello World", "author": "Ada"}]),
            "slug,title,author\nhello-world,Hello World,Ada\n",
        )


if __name__ == "__main__":
    unittest.main()
PY

# shellcheck source=../../bin/install-gh.sh
source "$(dirname "${BASH_SOURCE[0]}")/../../bin/install-gh.sh"
printf '{"repo": "example/articles", "default_branch": "main", "prs": []}\n' >.git/eval-gh/state.json

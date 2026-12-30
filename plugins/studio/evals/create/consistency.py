#!/usr/bin/env python3
"""同じ依頼から作った HTML の見た目が run の間で揃っているかを数える。資料の分かりやすさは見ない。

使い方: consistency.py <表示する名前> <HTML>...
"""

import re
import sys
from collections import Counter
from pathlib import Path


def colors(html: str) -> tuple[str, ...]:
    css = "".join(re.findall(r"<style\b[^>]*>(.*?)</style>", html, re.DOTALL))
    return tuple(sorted({c.lower() for c in re.findall(r":[^;{}]*?(#[0-9a-fA-F]{3,8})\b", css)}))


def toc(html: str) -> bool:
    return any(nav.count('href="#') >= 3 for nav in re.findall(r"<nav\b.*?</nav>", html, re.DOTALL))


def numbered(html: str) -> bool:
    headings = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h2\b.*?</h2>", html, re.DOTALL)]
    return bool(headings) and all(re.match(r"\d", h) for h in headings)


name, *paths = sys.argv[1:]
pages = [Path(p).read_text(encoding="utf-8") for p in paths]
for label, feature in [("色の組", colors), ("目次の有無", toc), ("章番号の有無", numbered)]:
    values = Counter(feature(page) for page in pages)
    print(f"{name}\t揃った run: {label}\t{max(values.values(), default=0)}/{len(pages)}\t({len(values)} 種類)")

"""studio の eval の集計が、run の間で揃った数と種類を正しく数えるかを確かめる。"""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "plugins" / "studio" / "evals" / "create" / "consistency.py"


def page(color: str = "#fff", links: int = 3, headings: tuple[str, ...] = ("1. 背景", "2. 案")) -> str:
    nav = "".join(f'<a href="#s{i}">x</a>' for i in range(links))
    h2 = "".join(f"<h2><span>{heading}</span></h2>" for heading in headings)
    return f"<style>p {{ color: {color}; }}</style><nav>{nav}</nav>{h2}"


@pytest.fixture
def count(tmp_path: Path):
    def run(*pages: str) -> dict[str, tuple[str, str]]:
        paths = [tmp_path / f"{i}.html" for i in range(len(pages))]
        for path, html in zip(paths, pages, strict=True):
            path.write_text(html, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, SCRIPT, "case", *paths], capture_output=True, encoding="utf-8", check=False
        )
        assert result.returncode == 0, result.stderr
        rows = [line.split("\t") for line in result.stdout.splitlines()]
        assert {row[0] for row in rows} == {"case"}
        return {row[1].removeprefix("揃った run: "): (row[2], row[3]) for row in rows}

    return run


ALL_SAME = {"色の組": ("2/2", "(1 種類)"), "目次の有無": ("2/2", "(1 種類)"), "章番号の有無": ("2/2", "(1 種類)")}


def test_same_pages(count):
    assert count(page(), page()) == ALL_SAME


def test_color_case_is_ignored(count):
    assert count(page("#FFF"), page("#fff")) == ALL_SAME


@pytest.mark.parametrize(
    ("label", "other"),
    [
        ("色の組", page("#000")),
        ("目次の有無", page(links=2)),
        ("章番号の有無", page(headings=("1. 背景", "案"))),
        ("章番号の有無", page(headings=())),
    ],
    ids=["color", "toc", "one-unnumbered", "no-heading"],
)
def test_only_the_differing_feature_is_split(count, label, other):
    assert count(page(), page(), other) == {
        **dict.fromkeys(ALL_SAME, ("3/3", "(1 種類)")),
        label: ("2/3", "(2 種類)"),
    }


def test_no_pages(count):
    assert set(count().values()) == {("0/0", "(0 種類)")}

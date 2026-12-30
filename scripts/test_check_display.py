"""studio の表示の検査を、ブラウザの代わりの playwright-cli で確かめる。実際のブラウザでの測定は見ない。"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent / "plugins" / "studio" / "skills" / "create"
SCRIPT = SKILL / "scripts" / "check-display.py"

FAKE = """#!{python}
import json, os, sys
from pathlib import Path
log = Path(os.environ["FAKE_LOG"])
args = [a for a in sys.argv[1:] if not a.startswith("-s=")]
with log.open("a") as f:
    f.write(json.dumps(args) + "\\n")
mode = os.environ.get("FAKE_MODE", "ok")
if mode == "no-browser" and args[0] == "open":
    sys.exit("browser is not installed")
if any(a.startswith("file:") for a in args):
    print('### Error\\nAccess to "file:" protocol is blocked.')
if mode == "no-shots" and args[0] == "screenshot":
    sys.exit("cannot write")
if args[:2] == ["--raw", "eval"]:
    calls = [json.loads(line) for line in log.read_text().splitlines()]
    width = int([c for c in calls if c[0] == "resize"][-1][1])
    dark = [c for c in calls if c[0] == "set-color-scheme"][-1][1] == "dark"
    if mode == "garbage":
        print("no result")
    else:
        wide = mode == "overflow" and width == 360
        over = ["table right=500"] if wide else []
        viewport = 1280 if mode == "stuck" else width
        print(json.dumps({{"viewport": viewport, "width": width, "scroll": 500 if wide else width, "dark": dark, "over": over}}))
"""


@pytest.fixture
def display(tmp_path: Path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    page = tmp_path / "page.html"
    page.write_text("<p>x</p>", encoding="utf-8")

    def run(mode: str | None = "ok", target: Path = page, *options: str) -> subprocess.CompletedProcess:
        if mode is not None:
            fake = bin_dir / "playwright-cli"
            fake.write_text(FAKE.format(python=sys.executable), encoding="utf-8")
            fake.chmod(0o755)
        env = {**os.environ, "PATH": str(bin_dir), "FAKE_LOG": str(tmp_path / "log"), "FAKE_MODE": mode or ""}
        return subprocess.run(
            [sys.executable, SCRIPT, *options, target], capture_output=True, text=True, env=env, check=False
        )

    return run


def test_no_overflow(display):
    result = display()
    assert result.returncode == 0, result.stderr
    assert result.stdout.count("OK") == 4


def test_page_content_is_passed_to_browser(display, tmp_path):
    page = tmp_path / "quoted.html"
    page.write_text('<p title="a">`${x}` \\ 日本語</p>\n', encoding="utf-8")
    assert display(target=page).returncode == 0
    calls = [json.loads(line) for line in (tmp_path / "log").read_text().splitlines()]
    code = next(c[-1] for c in calls if "run-code" in c)
    content = re.search(r"setContent\((.*)\)$", code)
    assert content
    assert json.loads(content[1]) == page.read_text(encoding="utf-8")


def test_screenshot_failure_does_not_hide_result(display, tmp_path):
    result = display("no-shots", tmp_path / "page.html", "--shots", str(tmp_path / "shots"))
    assert result.returncode == 0
    assert "スクリーンショット" in result.stderr


def test_overflow_names_width_and_element(display):
    result = display("overflow")
    assert result.returncode == 1
    assert result.stdout.count("NG 360px") == 2
    assert "table right=500" in result.stdout


@pytest.mark.parametrize("mode", [None, "no-browser", "garbage", "stuck"])
def test_unverified_is_not_failure(display, mode):
    result = display(mode)
    assert result.returncode == 3
    assert "未確認" in result.stderr


def test_unreadable_html_is_unverified(display, tmp_path):
    page = tmp_path / "sjis.html"
    page.write_bytes("<p>日本語</p>".encode("shift_jis"))
    result = display(target=page)
    assert result.returncode == 3
    assert "未確認" in result.stderr


def test_unusable_shots_directory_is_unverified(display, tmp_path):
    page = tmp_path / "page.html"
    result = display("ok", page, "--shots", str(page))
    assert result.returncode == 3
    assert "未確認" in result.stderr


def test_missing_file(display, tmp_path):
    assert display(target=tmp_path / "none.html").returncode == 2


def test_browser_is_closed_after_failure(display, tmp_path):
    display("garbage")
    assert '["close"]' in (tmp_path / "log").read_text()


EXAMPLE = (SKILL / "examples" / "decision" / "decision.html").read_text(encoding="utf-8")


def test_example_uses_current_base_css():
    assert (SKILL / "assets" / "base.css").read_text(encoding="utf-8").strip() in EXAMPLE


def test_example_keeps_shared_elements_in_place():
    before, after = [
        dict(re.findall(r'data-node="([^"]+)" transform="translate\(([^)]+)\)"', figure))
        for figure in re.findall(r'<svg viewBox="0 0 360 374".*?</svg>', EXAMPLE, re.DOTALL)
    ]
    assert len(before) == 5
    assert before.items() <= after.items()

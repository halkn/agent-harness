import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

STUDIO = Path(__file__).resolve().parent.parent / "plugins" / "studio"
KINDS = ("natural", "slash")
PAGE = "<style>p { color: #fff; }</style><h2>1. 背景</h2>"

FAKE_CLAUDE = """#!{python}
import json, os, sys, time
from pathlib import Path
base = Path(os.environ["FAKE_DIR"])
args = sys.argv[1:]
with (base / "claude.log").open("a") as f:
    f.write(json.dumps(args) + "\\n")
out = Path(args[args.index("--output-dir") + 1])
out.mkdir(parents=True)
if os.environ.get("FAKE_SLOW"):
    try:
        (base / "started").touch()
        time.sleep(30)
    except KeyboardInterrupt:
        time.sleep(1)
        (base / "cleaned").touch()
        sys.exit(130)
result = (base / "result.json").read_text()
(out / "aggregate-result.json").write_text(result)
sys.exit(3 if out.name == os.environ.get("FAKE_FAIL") else 0)
"""


class StudioCopy:
    def __init__(self, base: Path):
        self.base = base
        self.root = base / "repo"
        self.script = self.root / "plugins/studio/evals/create/eval.py"
        self.results = self.root / "plugins/studio/evals/results"
        shutil.copytree(STUDIO, self.root / "plugins/studio", ignore=shutil.ignore_patterns("results", "__pycache__"))
        self.path_without_playwright = base / "bin"
        self.path_without_playwright.mkdir()
        claude = self.path_without_playwright / "claude"
        claude.write_text(FAKE_CLAUDE.format(python=sys.executable), encoding="utf-8")
        claude.chmod(0o755)

    def env(self, **extra: str) -> dict[str, str]:
        return {**os.environ, "PATH": str(self.path_without_playwright), "FAKE_DIR": str(self.base), **extra}

    def run(self, *args: object, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, self.script, *map(str, args)],
            capture_output=True,
            encoding="utf-8",
            env=self.env(**env),
            check=False,
        )

    def claude_calls(self) -> list[list[str]]:
        return [json.loads(line) for line in (self.base / "claude.log").read_text(encoding="utf-8").splitlines()]


@pytest.fixture
def studio_copy(tmp_path: Path):
    yield StudioCopy(tmp_path)
    # 封じられたディレクトリが残ると、pytest が tmp_path を消せない。
    for run_dir in tmp_path.glob("kept-*"):
        unseal(run_dir)


def unseal(run_dir: Path) -> None:
    run_dir.chmod(0o700)
    (run_dir / "sealed").chmod(0o700)


def kept_run_trace(base: Path, name: str, html: str | None = PAGE) -> Path:
    run_dir = base / f"kept-{name}"
    cwd = run_dir / "sealed/home/cwd"
    cwd.mkdir(parents=True)
    (run_dir / "out").mkdir()
    if html is not None:
        (cwd / "review.html").write_text(html, encoding="utf-8")
    (run_dir / "sealed").chmod(0o000)
    run_dir.chmod(0o500)
    return run_dir / "out/trace.jsonl"


def run_result(trace: Path, error: str | None = None, **graders: bool) -> dict:
    return {
        "error": error,
        "tracePath": str(trace),
        "graders": [{"name": name.replace("_", "-"), "passed": passed} for name, passed in graders.items()],
    }


def result(name: str, *runs: dict, cost: float = 0.5) -> str:
    return json.dumps({"cases": [{"name": name, "arms": {"with": list(runs)}}], "costUsd": cost})


def write_result(out: Path, kind: str, text: str) -> None:
    (out / kind).mkdir(parents=True)
    (out / kind / "aggregate-result.json").write_text(text, encoding="utf-8")


def rows(stdout: str) -> dict[tuple[str, str], str]:
    fields = [line.split("\t") for line in stdout.splitlines() if "\t" in line]
    return {(f[0], f[1]): f[2] for f in fields}


def test_collect_counts_only_valid_runs(studio_copy, tmp_path):
    out = tmp_path / "out"
    runs = [
        run_result(kept_run_trace(tmp_path, "ok"), design_read=True, dark_theme=True, inline_svg=False),
        run_result(kept_run_trace(tmp_path, "ok2"), design_read=True, dark_theme=True, inline_svg=True),
        run_result(kept_run_trace(tmp_path, "error"), "timeout", design_read=True, dark_theme=True, inline_svg=True),
        run_result(kept_run_trace(tmp_path, "not-started"), design_read=False, dark_theme=True, inline_svg=True),
    ]
    write_result(out, "slash", result("create-slash", *runs, cost=1.25))
    done = studio_copy.run("collect", out)
    assert done.returncode == 0, done.stderr
    assert rows(done.stdout) == {
        ("create-slash", "揃った run: 色の組"): "2/2",
        ("create-slash", "揃った run: 目次の有無"): "2/2",
        ("create-slash", "揃った run: 章番号の有無"): "2/2",
        ("create-slash", "除いた run"): "2/4",
        ("create-slash", "dark-theme"): "2/2",
        ("create-slash", "design-read"): "2/2",
        ("create-slash", "inline-svg"): "1/2",
    }
    assert "$1.25" in done.stdout


def test_collect_saves_every_page_and_seals_again(studio_copy, tmp_path):
    out = tmp_path / "out"
    runs = [run_result(kept_run_trace(tmp_path, "ok")), run_result(kept_run_trace(tmp_path, "error"), "timeout")]
    write_result(out, "natural", result("create-natural", *runs))
    assert studio_copy.run("collect", out).returncode == 0
    for i, name in enumerate(["ok", "error"], start=1):
        assert (out / f"natural-{i}.html").read_text(encoding="utf-8") == PAGE
        assert (out / f"natural-{i}.display.txt").read_text(encoding="utf-8")
        run_dir = tmp_path / f"kept-{name}"
        assert stat.S_IMODE(run_dir.stat().st_mode) == 0o500
        run_dir.chmod(0o700)
        assert stat.S_IMODE((run_dir / "sealed").stat().st_mode) == 0


def test_collect_continues_without_page(studio_copy, tmp_path):
    out = tmp_path / "out"
    runs = [
        run_result(kept_run_trace(tmp_path, "none", html=None), dark_theme=False),
        run_result(tmp_path / "removed/out/trace.jsonl", dark_theme=False),
        run_result(kept_run_trace(tmp_path, "ok"), dark_theme=True),
    ]
    write_result(out, "natural", result("create-natural", *runs))
    done = studio_copy.run("collect", out)
    assert done.returncode == 0, done.stderr
    assert [p.name for p in sorted(out.glob("*.html"))] == ["natural-3.html"]
    assert rows(done.stdout)["create-natural", "dark-theme"] == "1/3"
    assert rows(done.stdout)["create-natural", "揃った run: 色の組"] == "1/1"


def test_collect_again_after_temp_is_removed(studio_copy, tmp_path):
    out = tmp_path / "out"
    write_result(out, "natural", result("create-natural", run_result(tmp_path / "removed/out/trace.jsonl")))
    (out / "natural-1.html").write_text(PAGE, encoding="utf-8")
    done = studio_copy.run("collect", out)
    assert rows(done.stdout)["create-natural", "揃った run: 色の組"] == "1/1"


def test_collect_does_not_follow_symlink(studio_copy, tmp_path):
    secret = tmp_path / "secret"
    secret.write_text("secret", encoding="utf-8")
    trace = kept_run_trace(tmp_path, "link", html=None)
    run_dir = trace.parent.parent
    unseal(run_dir)
    (run_dir / "sealed/home/cwd/review.html").symlink_to(secret)
    out = tmp_path / "out"
    write_result(out, "natural", result("create-natural", run_result(trace)))
    assert studio_copy.run("collect", out).returncode == 0
    assert not list(out.glob("*.html"))


@pytest.mark.parametrize(("good", "broken"), [KINDS, KINDS[::-1]], ids=["slash-broken", "natural-broken"])
def test_collect_reports_other_kind_when_one_is_broken(studio_copy, tmp_path, good, broken):
    out = tmp_path / "out"
    write_result(out, good, result(f"create-{good}", run_result(kept_run_trace(tmp_path, "ok"), dark_theme=True)))
    write_result(out, broken, "{")
    done = studio_copy.run("collect", out)
    assert done.returncode != 0
    assert (out / f"{good}-1.html").exists()
    assert rows(done.stdout)[f"create-{good}", "dark-theme"] == "1/1"


def test_collect_missing_directory(studio_copy, tmp_path):
    assert studio_copy.run("collect", tmp_path / "none").returncode != 0


@pytest.mark.parametrize(
    ("args", "runs", "cost", "kinds"),
    [
        ([], "1", "2", KINDS),
        (["3"], "3", "6", KINDS),
        (["1", "2.5", "slash"], "1", "2.5", ("slash",)),
    ],
    ids=["default", "cost-from-runs", "one-kind"],
)
def test_run_passes_limits_to_claude(studio_copy, args, runs, cost, kinds):
    (studio_copy.base / "result.json").write_text(result("create", cost=0.75), encoding="utf-8")
    done = studio_copy.run("run", *args)
    assert done.returncode == 0, done.stderr
    calls = studio_copy.claude_calls()
    assert [call[call.index("--case") + 1] for call in calls] == [f"create-{kind}" for kind in kinds]
    for call in calls:
        assert call[:3] == ["plugin", "eval", "plugins/studio"]
        assert call[call.index("--runs") + 1] == runs
        assert call[call.index("--max-cost-usd") + 1] == cost
    (out,) = studio_copy.results.iterdir()
    assert sorted(p.name for p in out.iterdir()) == sorted(kinds)
    assert done.stdout.count("$0.75") == len(kinds)


def test_run_failure_is_returned_after_collecting(studio_copy):
    (studio_copy.base / "result.json").write_text(result("create", cost=0.75), encoding="utf-8")
    done = studio_copy.run("run", FAKE_FAIL="natural")
    assert done.returncode == 3
    assert len(studio_copy.claude_calls()) == 2
    assert done.stdout.count("$0.75") == 2


@pytest.mark.parametrize("args", [["x"], ["1", "2", "other"]], ids=["runs", "kind"])
def test_run_rejects_bad_arguments_before_claude(studio_copy, args):
    assert studio_copy.run("run", *args).returncode == 2
    assert not (studio_copy.base / "claude.log").exists()


def test_interrupt_waits_for_claude_to_clean_up(studio_copy):
    # SIGINT を無視するシェル（& で起動したときなど）から回しても、子には無視を引き継がせない。
    previous = signal.signal(signal.SIGINT, signal.default_int_handler)
    try:
        process = subprocess.Popen(
            [sys.executable, studio_copy.script, "run"],
            env=studio_copy.env(FAKE_SLOW="1"),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    finally:
        signal.signal(signal.SIGINT, previous)
    try:
        deadline = time.monotonic() + 20
        while not (studio_copy.base / "started").exists():
            assert time.monotonic() < deadline
            time.sleep(0.05)
        os.killpg(process.pid, signal.SIGINT)
        assert process.wait(timeout=20) != 0
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
    assert (studio_copy.base / "cleaned").exists()
    assert len(studio_copy.claude_calls()) == 1

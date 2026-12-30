"""eval のケースの fixture が、claude plugin eval と同じ条件で動くかを確かめる。モデルは呼ばない。"""

import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
EVALS = [path for path in ROOT.glob("plugins/*/evals/*") if path.name != "results"]


def scaffolds() -> list[Path]:
    """case.yaml が scaffold_script に書いたスクリプト。"""
    found = []
    for case in sorted(path for directory in EVALS for path in directory.rglob("case.yaml")):
        script = yaml.safe_load(case.read_text(encoding="utf-8")).get("context", {}).get("scaffold_script")
        if script:
            found.append(case.parent / script)
    return found


SCAFFOLDS = scaffolds()


def test_every_fixture_is_used():
    fixtures = {path for directory in EVALS for path in directory.rglob("fixture.sh")}
    assert fixtures
    assert set(SCAFFOLDS) == fixtures


def test_shell_is_limited_to_executed_scripts():
    """シェルは lint していないので、検査が実際に動かすものだけを置く。"""
    # install-*.sh は fixture が source し、subagent-rules.sh は check-plugins.py が動かす。
    allowed = {
        *SCAFFOLDS,
        ROOT / "plugins/craft/evals/bin/install-gh.sh",
        ROOT / "plugins/craft/evals/bin/install-git.sh",
        ROOT / "plugins/craft/hooks/subagent-rules.sh",
    }
    listed = subprocess.run(["git", "ls-files", "*.sh"], cwd=ROOT, capture_output=True, encoding="utf-8", check=True)
    assert {ROOT / path for path in listed.stdout.splitlines()} == allowed


@pytest.mark.parametrize("script", SCAFFOLDS, ids=lambda path: str(path.parent.relative_to(ROOT / "plugins")))
def test_fixture(script, tmp_path):
    # scaffold は、空の作業ディレクトリで、PATH・一時の HOME・TMPDIR などだけを渡されて動く。
    # https://code.claude.com/docs/en/plugin-evals#add-setup-or-history-with-case-yaml
    home, temp, cwd = (tmp_path / name for name in ("home", "tmp", "cwd"))
    for directory in (home, temp, cwd):
        directory.mkdir()
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "TMPDIR": str(temp), "TERM": "dumb"}

    def run(*command: str | Path) -> str:
        done = subprocess.run(command, cwd=cwd, env=env, capture_output=True, encoding="utf-8", check=False)
        assert done.returncode == 0, done.stderr
        return done.stdout

    run("bash", script)
    assert [path for path in cwd.iterdir() if path.name != ".git"]

    # 子のセッションは、fixture が .git/eval-gh/ に置いた git と gh を使う。
    stand_in = cwd / ".git/eval-gh"
    env["PATH"] = f"{stand_in}{os.pathsep}{env['PATH']}"
    if (cwd / ".git").exists():
        assert run(stand_in / "git", "log", "--oneline")
    if (stand_in / "gh").exists():
        assert isinstance(json.loads(run(stand_in / "gh", "pr", "list", "--state", "all", "--json", "number")), list)

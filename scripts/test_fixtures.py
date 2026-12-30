import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
EVALS = [path for path in ROOT.glob("plugins/*/evals/*") if path.name != "results"]


def scaffolds() -> list[Path]:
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
    sourced_by_fixtures = {ROOT / "plugins/craft/evals/bin" / name for name in ("install-gh.sh", "install-git.sh")}
    run_by_check_plugins = {ROOT / "plugins/craft/hooks/subagent-rules.sh"}
    listed = subprocess.run(["git", "ls-files", "*.sh"], cwd=ROOT, capture_output=True, encoding="utf-8", check=True)
    assert {ROOT / path for path in listed.stdout.splitlines()} == {
        *SCAFFOLDS,
        *sourced_by_fixtures,
        *run_by_check_plugins,
    }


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

    git_and_gh_stand_ins = cwd / ".git/eval-gh"
    env["PATH"] = f"{git_and_gh_stand_ins}{os.pathsep}{env['PATH']}"
    if (cwd / ".git").exists():
        assert run(git_and_gh_stand_ins / "git", "log", "--oneline")
    if (git_and_gh_stand_ins / "gh").exists():
        assert isinstance(
            json.loads(run(git_and_gh_stand_ins / "gh", "pr", "list", "--state", "all", "--json", "number")), list
        )

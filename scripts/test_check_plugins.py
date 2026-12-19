# /// script
# requires-python = ">=3.12"
# dependencies = ["pytest==9.2.0"]
# ///
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

SCRIPT = Path(__file__).with_name("check-plugins.py")
REPO = SCRIPT.parent.parent

spec = importlib.util.spec_from_file_location("check_plugins", SCRIPT)
check_plugins = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_plugins)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_marketplace(root: Path, plugins: list) -> None:
    write(root / ".claude-plugin" / "marketplace.json", json.dumps({"name": "m", "plugins": plugins}))


PLUGINS = ["harness", "craft"]


def entry(name: str = "harness", **fields) -> dict:
    return {"name": name, "source": f"./plugins/{name}", "strict": False, **fields}


def entries(*extra: dict, **harness_fields) -> list[dict]:
    return [entry(**harness_fields), entry("craft"), *extra]


RULES_HOOK = {"type": "command", "command": 'cat "${CLAUDE_PLUGIN_ROOT}/rules.md"'}


def hooks(event: str = "SessionStart", command: str = 'cat "${CLAUDE_PLUGIN_ROOT}/rules.md"') -> str:
    return json.dumps({"hooks": {event: [{"hooks": [{"type": "command", "command": command}]}]}})


def write_skill(root: Path, dir_name: str, name: str | None = None, description: str = "使う場面") -> Path:
    path = root / "plugins" / "harness" / "skills" / dir_name / "SKILL.md"
    write(path, f"---\nname: {name or dir_name}\ndescription: {description}\n---\n\n本文\n")
    return path


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    write_marketplace(tmp_path, entries())
    write_skill(tmp_path, "git-flow")
    for name in PLUGINS:
        write(tmp_path / "plugins" / name / "rules.md", "# 規範\n")
        write(tmp_path / "plugins" / name / "hooks" / "hooks.json", hooks())
    return tmp_path


def only_error(root: Path) -> str:
    errors = check_plugins.check(root)
    assert len(errors) == 1, errors
    return errors[0]


def test_valid_layout_has_no_errors(repo):
    assert check_plugins.check(repo) == []


def test_this_repository_has_no_errors():
    assert check_plugins.check(REPO) == []


def test_plugin_directory_without_entry(repo):
    write(repo / "plugins" / "comms" / "rules.md", "# 規範\n")
    write(repo / "plugins" / "comms" / "hooks" / "hooks.json", hooks())
    assert "plugins/comms" in only_error(repo)


def test_entry_without_plugin_directory(repo):
    write_marketplace(repo, entries(entry("comms")))
    assert "plugins/comms/" in only_error(repo)


def test_duplicate_entries(repo):
    write_marketplace(repo, entries(entry()))
    assert "複数" in only_error(repo)


def test_source_not_matching_directory(repo):
    write_marketplace(repo, entries(source="./plugins/other"))
    assert "source" in only_error(repo)


@pytest.mark.parametrize("fields", [{}, {"strict": True}], ids=["omitted", "true"])
def test_strict_not_false(repo, fields):
    plugin = {"name": "harness", "source": "./plugins/harness", **fields}
    write_marketplace(repo, [plugin, entry("craft")])
    assert "strict" in only_error(repo)


def test_entry_with_version(repo):
    write_marketplace(repo, entries(version="1.0.0"))
    assert "version" in only_error(repo)


@pytest.mark.parametrize("field", check_plugins.COMPONENT_FIELDS)
def test_entry_with_component_field(repo, field):
    write_marketplace(repo, entries(**{field: "./x"}))
    assert field in only_error(repo)


def test_plugin_json_present(repo):
    write(repo / "plugins" / "harness" / ".claude-plugin" / "plugin.json", "{}")
    assert "plugin.json" in only_error(repo)


def test_marketplace_json_unreadable(repo):
    write(repo / ".claude-plugin" / "marketplace.json", "{")
    assert "marketplace.json" in only_error(repo)


def test_skill_directory_without_skill_md(repo):
    (repo / "plugins" / "harness" / "skills" / "handoff").mkdir()
    assert "handoff/SKILL.md" in only_error(repo)


def test_skill_md_in_wrong_case(repo):
    path = write_skill(repo, "handoff")
    path.rename(path.with_name("skill.md"))
    assert "handoff/SKILL.md" in only_error(repo)


def test_skill_without_frontmatter(repo):
    write(repo / "plugins" / "harness" / "skills" / "handoff" / "SKILL.md", "# handoff\n")
    assert "frontmatter" in only_error(repo)


def test_skill_frontmatter_not_yaml(repo):
    write(repo / "plugins" / "harness" / "skills" / "handoff" / "SKILL.md", "---\nname: [\n---\n")
    assert "YAML" in only_error(repo)


def test_skill_without_name(repo):
    write(repo / "plugins" / "harness" / "skills" / "handoff" / "SKILL.md", "---\ndescription: d\n---\n")
    assert "name" in only_error(repo)


def test_skill_name_differs_from_directory(repo):
    write_skill(repo, "handoff", name="hand-off")
    assert "ディレクトリ名" in only_error(repo)


@pytest.mark.parametrize("name", ["Handoff", "hand_off", "hand--off", "-handoff", "a" * 65])
def test_skill_name_breaks_naming_rule(repo, name):
    write_skill(repo, name)
    assert name in only_error(repo)


def test_skill_name_at_length_limit(repo):
    write_skill(repo, "a" * 64)
    assert check_plugins.check(repo) == []


@pytest.mark.parametrize("description", ["''", "d" * 1025], ids=["empty", "too-long"])
def test_skill_description_out_of_range(repo, description):
    write_skill(repo, "handoff", description=description)
    assert "description" in only_error(repo)


def test_skill_description_at_length_limit(repo):
    write_skill(repo, "handoff", description="d" * 1024)
    assert check_plugins.check(repo) == []


@pytest.mark.parametrize("name", PLUGINS)
def test_rules_over_hook_output_limit(repo, name):
    write(repo / "plugins" / name / "rules.md", "あ" * 10_001)
    assert f"plugins/{name}/rules.md" in only_error(repo)


@pytest.mark.parametrize("name", PLUGINS)
def test_rules_at_hook_output_limit(repo, name):
    write(repo / "plugins" / name / "rules.md", "あ" * 10_000)
    assert check_plugins.check(repo) == []


@pytest.mark.parametrize("name", PLUGINS)
def test_rules_missing(repo, name):
    (repo / "plugins" / name / "rules.md").unlink()
    assert f"plugins/{name}/rules.md" in only_error(repo)


@pytest.mark.parametrize("name", PLUGINS)
def test_rules_hook_missing(repo, name):
    (repo / "plugins" / name / "hooks" / "hooks.json").unlink()
    assert f"plugins/{name}/hooks/hooks.json" in only_error(repo)


@pytest.mark.parametrize("name", PLUGINS)
def test_rules_hook_not_json(repo, name):
    write(repo / "plugins" / name / "hooks" / "hooks.json", "{")
    assert f"plugins/{name}/hooks/hooks.json" in only_error(repo)


@pytest.mark.parametrize(
    "text",
    [
        hooks(event="PreToolUse"),
        hooks(command='cat "${CLAUDE_PLUGIN_ROOT}/README.md"'),
        json.dumps({"hooks": {"SessionStart": [{"hooks": [{"type": "prompt", "command": 'cat "${CLAUDE_PLUGIN_ROOT}/rules.md"'}]}]}}),
        json.dumps({"hooks": {"SessionStart": {}}}),
        json.dumps({"hooks": []}),
        json.dumps({"hooks": {"SessionStart": ["x", {"hooks": {}}]}}),
        json.dumps({"hooks": {"SessionStart": [{"matcher": "compact", "hooks": [RULES_HOOK]}]}}),
        json.dumps({"hooks": {"SessionStart": [{"hooks": [{**RULES_HOOK, "async": True}]}]}}),
        "[]",
    ],
    ids=[
        "other-event",
        "other-file",
        "not-command",
        "malformed-event",
        "hooks-not-object",
        "malformed-group",
        "matcher",
        "async",
        "not-object",
    ],
)
@pytest.mark.parametrize("name", PLUGINS)
def test_rules_hook_does_not_output_rules(repo, name, text):
    write(repo / "plugins" / name / "hooks" / "hooks.json", text)
    assert f"plugins/{name}/hooks/hooks.json" in only_error(repo)


@pytest.mark.parametrize("name", PLUGINS)
def test_rules_hook_in_later_group(repo, name):
    other = {"type": "command", "command": "true"}
    text = json.dumps({"hooks": {"SessionStart": [{"hooks": [other]}, {"hooks": [other, RULES_HOOK]}]}})
    write(repo / "plugins" / name / "hooks" / "hooks.json", text)
    assert check_plugins.check(repo) == []


@pytest.mark.parametrize("file", ["rules.md", "hooks/hooks.json"])
def test_file_not_utf8(repo, file):
    path = repo / "plugins" / "craft" / file
    path.write_bytes("規範".encode("shift_jis"))
    assert f"plugins/craft/{file}" in only_error(repo)


def test_craft_entry_broken_alone(repo):
    write_marketplace(repo, [entry(), entry("craft", strict=True)])
    assert "craft" in only_error(repo)


def test_craft_plugin_json_present(repo):
    write(repo / "plugins" / "craft" / ".claude-plugin" / "plugin.json", "{}")
    assert "plugins/craft/" in only_error(repo)


def test_exit_code_and_stderr(repo):
    def run():
        return subprocess.run([sys.executable, SCRIPT, repo], capture_output=True, text=True)

    assert run().returncode == 0
    write_skill(repo, "handoff", name="hand-off")
    result = run()
    assert result.returncode == 1
    assert "handoff/SKILL.md" in result.stderr


@pytest.mark.parametrize("skill", ["craft/skills/mode", "harness/skills/session-retrospective"])
def test_explicit_invocation_only(skill):
    directory = REPO / "plugins" / skill
    frontmatter = yaml.safe_load(check_plugins.read_frontmatter(directory / "SKILL.md"))
    assert frontmatter["disable-model-invocation"] is True
    config = yaml.safe_load((directory / "agents/openai.yaml").read_text(encoding="utf-8"))
    assert config["policy"]["allow_implicit_invocation"] is False

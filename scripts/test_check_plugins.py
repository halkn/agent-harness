import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("check-plugins.py")
REPO = SCRIPT.parent.parent

spec = importlib.util.spec_from_file_location("check_plugins", SCRIPT)
assert spec
assert spec.loader
check_plugins = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_plugins)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_marketplace(root: Path, plugins: list) -> None:
    write(root / ".claude-plugin" / "marketplace.json", json.dumps({"name": "m", "plugins": plugins}))


PLUGINS = ["base", "craft"]


def entry(name: str = "base", **fields) -> dict:
    return {"name": name, "source": f"./plugins/{name}", "strict": False, **fields}


def entries(*extra: dict, **base_fields) -> list[dict]:
    return [entry(**base_fields), entry("craft"), *extra]


RULES_HOOK = {"type": "command", "command": check_plugins.RULES_HOOK_COMMAND}
SUBAGENT_RULES_HOOK = {"type": "command", "command": check_plugins.SUBAGENT_RULES_HOOK_COMMAND}
SUBAGENT_RULES_SCRIPT = (REPO / "plugins" / "craft" / check_plugins.SUBAGENT_RULES_SCRIPT).read_text(encoding="utf-8")


def hooks(**events: list) -> str:
    defaults = {"SessionStart": [{"hooks": [RULES_HOOK]}], "SubagentStart": [{"hooks": [SUBAGENT_RULES_HOOK]}]}
    merged = {**defaults, **events}
    return json.dumps({"hooks": {event: groups for event, groups in merged.items() if groups is not None}})


def write_skill(root: Path, dir_name: str, name: str | None = None, description: str = "使う場面") -> Path:
    path = root / "plugins" / "base" / "skills" / dir_name / "SKILL.md"
    write(path, f"---\nname: {name or dir_name}\ndescription: {description}\n---\n\n本文\n")
    return path


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    write_marketplace(tmp_path, entries())
    write_skill(tmp_path, "git-flow")
    for name in PLUGINS:
        write(tmp_path / "plugins" / name / "rules.md", "# 規範\n")
        write(tmp_path / "plugins" / name / "hooks" / "hooks.json", hooks())
        write(tmp_path / "plugins" / name / check_plugins.SUBAGENT_RULES_SCRIPT, SUBAGENT_RULES_SCRIPT)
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
    write(repo / "plugins" / "comms" / check_plugins.SUBAGENT_RULES_SCRIPT, SUBAGENT_RULES_SCRIPT)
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
    plugin = {"name": "base", "source": "./plugins/base", **fields}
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
    write(repo / "plugins" / "base" / ".claude-plugin" / "plugin.json", "{}")
    assert "plugin.json" in only_error(repo)


def test_marketplace_json_unreadable(repo):
    write(repo / ".claude-plugin" / "marketplace.json", "{")
    assert "marketplace.json" in only_error(repo)


def test_skill_directory_without_skill_md(repo):
    (repo / "plugins" / "base" / "skills" / "handoff").mkdir()
    assert "handoff/SKILL.md" in only_error(repo)


def test_skill_md_in_wrong_case(repo):
    path = write_skill(repo, "handoff")
    path.rename(path.with_name("skill.md"))
    assert "handoff/SKILL.md" in only_error(repo)


def test_skill_without_frontmatter(repo):
    write(repo / "plugins" / "base" / "skills" / "handoff" / "SKILL.md", "# handoff\n")
    assert "frontmatter" in only_error(repo)


def test_skill_frontmatter_not_yaml(repo):
    write(repo / "plugins" / "base" / "skills" / "handoff" / "SKILL.md", "---\nname: [\n---\n")
    assert "YAML" in only_error(repo)


def test_skill_without_name(repo):
    write(repo / "plugins" / "base" / "skills" / "handoff" / "SKILL.md", "---\ndescription: d\n---\n")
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


def broken_groups(command: str) -> list:
    hook = {"type": "command", "command": command}
    return [
        [{"hooks": [{"type": "command", "command": 'cat "${CLAUDE_PLUGIN_ROOT}/README.md"'}]}],
        [{"hooks": [{**hook, "type": "prompt"}]}],
        {},
        ["x", {"hooks": {}}],
        [{"matcher": "compact", "hooks": [hook]}],
        [{"hooks": [{**hook, "async": True}]}],
        None,
    ]


BROKEN_IDS = ["other-file", "not-command", "malformed-event", "malformed-group", "matcher", "async", "missing"]


@pytest.mark.parametrize(
    ("event", "groups"),
    [("SessionStart", g) for g in broken_groups(check_plugins.RULES_HOOK_COMMAND)]
    + [("SubagentStart", g) for g in broken_groups(check_plugins.SUBAGENT_RULES_HOOK_COMMAND)],
    ids=[f"session-{i}" for i in BROKEN_IDS] + [f"subagent-{i}" for i in BROKEN_IDS],
)
@pytest.mark.parametrize("name", PLUGINS)
def test_rules_hook_does_not_output_rules(repo, name, event, groups):
    write(repo / "plugins" / name / "hooks" / "hooks.json", hooks(**{event: groups}))
    error = only_error(repo)
    assert f"plugins/{name}/hooks/hooks.json" in error
    assert event in error


@pytest.mark.parametrize("text", [json.dumps({"hooks": []}), "[]"], ids=["hooks-not-object", "not-object"])
@pytest.mark.parametrize("name", PLUGINS)
def test_hooks_json_without_hooks_object(repo, name, text):
    write(repo / "plugins" / name / "hooks" / "hooks.json", text)
    errors = check_plugins.check(repo)
    assert len(errors) == 2, errors
    assert all(f"plugins/{name}/hooks/hooks.json" in e for e in errors)


@pytest.mark.parametrize("name", PLUGINS)
def test_rules_hook_in_later_group(repo, name):
    other = {"type": "command", "command": "true"}
    text = hooks(SessionStart=[{"hooks": [other]}, {"hooks": [other, RULES_HOOK]}])
    write(repo / "plugins" / name / "hooks" / "hooks.json", text)
    assert check_plugins.check(repo) == []


@pytest.mark.parametrize("posix", [False, True], ids=["default", "posixly-correct"])
@pytest.mark.parametrize("name", PLUGINS)
def test_subagent_rules_with_characters_to_escape(repo, name, posix, monkeypatch):
    # awk は POSIXLY_CORRECT の有無で gsub の置換文字列のバックスラッシュの解釈を変える。
    monkeypatch.delenv("POSIXLY_CORRECT", raising=False)
    if posix:
        monkeypatch.setenv("POSIXLY_CORRECT", "1")
    write(repo / "plugins" / name / "rules.md", '# 規範\n\n- `"引用"` と \\ と\tタブ\n')
    assert check_plugins.check(repo) == []


@pytest.mark.parametrize("name", PLUGINS)
def test_subagent_rules_script_missing(repo, name):
    (repo / "plugins" / name / check_plugins.SUBAGENT_RULES_SCRIPT).unlink()
    assert f"plugins/{name}/hooks/subagent-rules.sh" in only_error(repo)


@pytest.mark.parametrize(
    ("script", "expected"),
    [
        ("exit 3\n", "終了コード 3"),
        ("echo '# 規範'\n", "JSON ではない"),
        (
            """printf '%s\\n' '{"hookSpecificOutput":{"hookEventName":"SubagentStart","additionalContext":"古い規範\\n"}}'\n""",
            "一致しない",
        ),
        (
            """printf '%s\\n' '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"# 規範\\n"}}'\n""",
            "SubagentStart ではない",
        ),
        (
            """printf '%s\\n' '{"hookSpecificOutput":{"hookEventName":"SubagentStart","additionalContext":null}}'\n""",
            "文字列ではない",
        ),
    ],
    ids=["fails", "plain-text", "stale-context", "wrong-event", "context-not-string"],
)
@pytest.mark.parametrize("name", PLUGINS)
def test_subagent_rules_script_output_wrong(repo, name, script, expected):
    write(repo / "plugins" / name / check_plugins.SUBAGENT_RULES_SCRIPT, script)
    error = only_error(repo)
    assert f"plugins/{name}/hooks/subagent-rules.sh" in error
    assert expected in error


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


@pytest.fixture
def explicit_repo(repo: Path) -> Path:
    write_marketplace(repo, entries(entry("studio")))
    write_explicit_skill(repo, "disable-model-invocation: true\n")
    return repo


def write_explicit_skill(root: Path, extra: str) -> None:
    write(
        root / "plugins" / "studio" / "skills" / "create" / "SKILL.md",
        f"---\nname: create\ndescription: 使う場面\n{extra}---\n\n本文\n",
    )


def test_explicit_only_plugin_without_rules_and_hooks(explicit_repo):
    assert check_plugins.check(explicit_repo) == []


@pytest.mark.parametrize(("file", "text"), [("rules.md", "# 規範\n"), ("hooks/hooks.json", hooks())])
def test_explicit_only_plugin_with_resident_file(explicit_repo, file, text):
    write(explicit_repo / "plugins" / "studio" / file, text)
    assert f"plugins/studio/{file}" in only_error(explicit_repo)


@pytest.mark.parametrize(
    "extra",
    ["", "disable-model-invocation: false\n", 'disable-model-invocation: "true"\n'],
    ids=["omitted", "false", "string"],
)
def test_explicit_only_plugin_with_model_invocable_skill(explicit_repo, extra):
    write_explicit_skill(explicit_repo, extra)
    error = only_error(explicit_repo)
    assert "plugins/studio/skills/create/SKILL.md" in error
    assert "disable-model-invocation" in error


@pytest.mark.parametrize("file", ["rules.md", "hooks/hooks.json"])
def test_undeclared_plugin_still_needs_resident_file(explicit_repo, file):
    (explicit_repo / "plugins" / "craft" / file).unlink()
    assert f"plugins/craft/{file}" in only_error(explicit_repo)


def test_exit_code_and_stderr(repo):
    def run():
        return subprocess.run([sys.executable, SCRIPT, repo], capture_output=True, text=True, check=False)

    assert run().returncode == 0
    write_skill(repo, "handoff", name="hand-off")
    result = run()
    assert result.returncode == 1
    assert "handoff/SKILL.md" in result.stderr

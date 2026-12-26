# /// script
# requires-python = ">=3.12"
# dependencies = ["pyyaml==6.0.3"]
# ///
"""マーケットプレイス halkn の plugin の構成と、claude plugin validate が見ない点を検証する。

- marketplace.json のエントリと plugins/<name>/ が 1 対 1 で、source が "./plugins/<name>" であること
- エントリの strict が false であること。plugin.json の無い plugin を、strict が既定の true のままだと
  claude.ai・Cowork のマーケットプレイス同期が拒否する(CLI は通る。anthropics/claude-code#91933)
- plugins/<name>/.claude-plugin/plugin.json が無いこと。version の無い plugin.json は
  claude plugin validate --strict の警告になり、version を書くと版を上げるまで利用者に commit が届かない
- エントリが version もコンポーネントの指定(skills など)も持たないこと。コンポーネントは既定の走査に任せる
- SKILL.md の frontmatter の name がディレクトリ名と一致し、agentskills.io の命名規則に従い、
  description が規則の長さに収まること。claude plugin validate は name とディレクトリ名の食い違いを通す
- plugin は、規範を常駐させるものと、明示起動専用のもの(EXPLICIT_ONLY に名前を宣言する)の 2 つに分かれる。
  ファイルが無いことから区分を推定すると、規範や hook を誤って消した plugin が明示起動専用として通る
- 明示起動専用の plugin は rules.md と hooks/hooks.json を持たず、すべての skill の frontmatter に
  disable-model-invocation: true があること。どれかが欠けると、起動していない会話にも影響する
- 規範を常駐させる plugin は rules.md を持ち、SessionStart hook の出力の上限(10,000 字)以下であること。超えると
  先頭の 2,000 字の preview とファイルのパスに置き換わり、規範の後半が Claude に届かない
- 規範を常駐させる plugin は hooks/hooks.json の SessionStart に、matcher の無いグループで、async でない
  command hook として RULES_HOOK_COMMAND と完全に一致するコマンドを持つこと。
  claude plugin validate は skills・agents・commands の無い plugin を検証できず、hooks.json が壊れても
  rules.md の検査は通るので、規範が届かなくなったことに気付けない
- 同じく SubagentStart に SUBAGENT_RULES_HOOK_COMMAND を持ち、そのコマンドの出力の
  hookSpecificOutput.additionalContext が rules.md と一致すること。SessionStart の出力は subagent に届かず、
  SubagentStart はプレーンテキストの stdout を受け取らないので、JSON に組み立てた出力を確かめる

問題があれば stderr に出して終了コード 1 で終わる。
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

HOOK_OUTPUT_LIMIT = 10_000
RULES_HOOK_COMMAND = 'cat "${CLAUDE_PLUGIN_ROOT}/rules.md"'
SUBAGENT_RULES_HOOK_COMMAND = 'sh "${CLAUDE_PLUGIN_ROOT}/hooks/subagent-rules.sh"'
SUBAGENT_RULES_SCRIPT = Path("hooks/subagent-rules.sh")

EXPLICIT_ONLY = {"studio"}

COMPONENT_FIELDS = [
    "commands",
    "agents",
    "skills",
    "hooks",
    "mcpServers",
    "lspServers",
    "outputStyles",
    "workflows",
    "themes",
    "monitors",
    "experimental",
]

# https://agentskills.io/specification の name の規則。
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SKILL_NAME_MAX = 64
DESCRIPTION_MAX = 1024


def check_marketplace(root: Path) -> list[str]:
    path = root / ".claude-plugin" / "marketplace.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return [f"{path.relative_to(root)}: 読めない: {e}"]
    plugins = data.get("plugins") if isinstance(data, dict) else None
    if not isinstance(plugins, list) or not all(isinstance(p, dict) for p in plugins):
        return ["marketplace.json: plugins がオブジェクトの配列ではない"]

    errors = []
    dirs = {p.name for p in (root / "plugins").iterdir() if p.is_dir()}
    names = [p.get("name") for p in plugins]
    for name in sorted(dirs - set(names)):
        errors.append(f"plugins/{name}: marketplace.json にエントリが無い")
    for name in sorted({n for n in names if names.count(n) > 1}):
        errors.append(f"marketplace.json: {name} のエントリが複数ある")

    for entry in plugins:
        name = entry.get("name")
        if name not in dirs:
            errors.append(f"marketplace.json: {name} に対応する plugins/{name}/ が無い")
        if entry.get("source") != f"./plugins/{name}":
            errors.append(f'marketplace.json: {name} の source が "./plugins/{name}" ではない: {entry.get("source")!r}')
        if entry.get("strict") is not False:
            errors.append(f"marketplace.json: {name} の strict が false ではない: {entry.get('strict')!r}")
        if "version" in entry:
            errors.append(f"marketplace.json: {name} に version がある")
        errors.extend(
            f"marketplace.json: {name} に {field} がある。既定の走査に任せる"
            for field in COMPONENT_FIELDS
            if field in entry
        )
    for name in sorted(dirs):
        if (root / "plugins" / name / ".claude-plugin" / "plugin.json").exists():
            errors.append(f"plugins/{name}/.claude-plugin/plugin.json: 置かない。マーケットプレイスのエントリをマニフェストにする")
    return errors


def read_frontmatter(path: Path) -> str | None:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].rstrip() != "---":
        return None
    for i, line in enumerate(lines[1:], start=1):
        if line.rstrip() == "---":
            return "\n".join(lines[1:i])
    return None


def check_skill(path: Path, rel: str, explicit_only: bool) -> list[str]:
    text = read_frontmatter(path)
    if text is None:
        return [f"{rel}: frontmatter が無い"]
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as e:
        return [f"{rel}: frontmatter が YAML として読めない: {e}"]
    if not isinstance(data, dict):
        return [f"{rel}: frontmatter がマッピングではない"]

    dir_name = path.parent.name
    name = data.get("name")
    if not isinstance(name, str) or not name:
        return [f"{rel}: frontmatter に name が無い"]
    errors = []
    if name != dir_name:
        errors.append(f"{rel}: name '{name}' がディレクトリ名 '{dir_name}' と一致しない")
    if not SKILL_NAME.fullmatch(name) or len(name) > SKILL_NAME_MAX:
        errors.append(f"{rel}: name '{name}' が小文字・数字・単独のハイフンの {SKILL_NAME_MAX} 字以内ではない")
    description = data.get("description")
    if not isinstance(description, str) or not 1 <= len(description) <= DESCRIPTION_MAX:
        errors.append(f"{rel}: description が 1〜{DESCRIPTION_MAX} 字の文字列ではない")
    if explicit_only and data.get("disable-model-invocation") is not True:
        errors.append(f"{rel}: 明示起動専用の plugin の skill に disable-model-invocation: true が無い")
    return errors


def check_no_resident_files(root: Path, plugin_dir: Path) -> list[str]:
    return [
        f"{path.relative_to(root)}: 明示起動専用の plugin に置かない。起動していない会話にも効く"
        for path in (plugin_dir / "rules.md", plugin_dir / "hooks" / "hooks.json")
        if path.exists()
    ]


def check_rules(root: Path, plugin_dir: Path) -> list[str]:
    path = plugin_dir / "rules.md"
    rel = path.relative_to(root)
    try:
        length = len(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as e:
        return [f"{rel}: 読めない: {e}"]
    if length > HOOK_OUTPUT_LIMIT:
        return [f"{rel}: {length} 字で、hook の出力の上限 {HOOK_OUTPUT_LIMIT} 字を超える"]
    return []


def has_command_hook(hooks_json: object, event: str, command: str) -> bool:
    if not isinstance(hooks_json, dict) or not isinstance(hooks_json.get("hooks"), dict):
        return False
    groups = hooks_json["hooks"].get(event)
    if not isinstance(groups, list):
        return False
    return any(
        isinstance(hook, dict)
        and hook.get("type") == "command"
        and hook.get("command") == command
        and not hook.get("async")
        for group in groups
        if isinstance(group, dict) and "matcher" not in group and isinstance(group.get("hooks"), list)
        for hook in group["hooks"]
    )


def check_rules_hook(root: Path, plugin_dir: Path) -> list[str]:
    path = plugin_dir / "hooks" / "hooks.json"
    rel = path.relative_to(root)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        return [f"{rel}: 読めない: {e}"]
    return [
        f"{rel}: {event} の matcher の無いグループに、{command} と完全に一致する同期の command hook が無い"
        for event, command in [
            ("SessionStart", RULES_HOOK_COMMAND),
            ("SubagentStart", SUBAGENT_RULES_HOOK_COMMAND),
        ]
        if not has_command_hook(data, event, command)
    ]


def check_subagent_rules_output(root: Path, plugin_dir: Path) -> list[str]:
    script = plugin_dir / SUBAGENT_RULES_SCRIPT
    rel = script.relative_to(root)
    try:
        rules = (plugin_dir / "rules.md").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    if not script.is_file():
        return [f"{rel}: 無い"]
    result = subprocess.run(
        ["sh", script],
        env={**os.environ, "CLAUDE_PLUGIN_ROOT": str(plugin_dir)},
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        return [f"{rel}: 終了コード {result.returncode}: {result.stderr.strip()}"]
    try:
        output = json.loads(result.stdout)
        context = output["hookSpecificOutput"]["additionalContext"]
        event = output["hookSpecificOutput"]["hookEventName"]
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        return [f"{rel}: 出力が hookSpecificOutput.additionalContext を持つ JSON ではない: {e}"]
    if not isinstance(context, str):
        return [f"{rel}: additionalContext が文字列ではない: {context!r}"]
    errors = []
    if event != "SubagentStart":
        errors.append(f"{rel}: hookEventName が SubagentStart ではない: {event!r}")
    if context.rstrip("\n") != rules.rstrip("\n"):
        errors.append(f"{rel}: additionalContext が rules.md と一致しない")
    return errors


def check(root: Path) -> list[str]:
    errors = check_marketplace(root)
    for skill_dir in sorted(p for p in root.glob("plugins/*/skills/*") if p.is_dir()):
        path = skill_dir / "SKILL.md"
        rel = str(path.relative_to(root))
        # macOS の既定のファイルシステムは大文字小文字を区別せず、skill.md でも exists() が通る。
        if "SKILL.md" not in {p.name for p in skill_dir.iterdir()}:
            errors.append(f"{rel}: 無い")
            continue
        errors += check_skill(path, rel, explicit_only=skill_dir.parent.parent.name in EXPLICIT_ONLY)
    for plugin_dir in sorted(p for p in (root / "plugins").iterdir() if p.is_dir()):
        if plugin_dir.name in EXPLICIT_ONLY:
            errors += check_no_resident_files(root, plugin_dir)
            continue
        errors += check_rules(root, plugin_dir)
        errors += check_rules_hook(root, plugin_dir)
        errors += check_subagent_rules_output(root, plugin_dir)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="リポジトリのルート(既定: このスクリプトの親)",
    )
    root = parser.parse_args().root
    errors = check(root)
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

"""reflect の抽出が、対象のリポジトリの、期間の中の、利用者の発言だけを 1 回ずつ出すかを確かめる。"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins/craft/skills/reflect/scripts/transcripts.py"
IN_PERIOD = "2026-12-10T09:00:00.000Z"


def project_name(path: Path) -> str:
    return re.sub(r"[^a-zA-Z0-9]", "-", str(path))


def user(text, at=IN_PERIOD, **fields):
    return {"type": "user", "timestamp": at, "message": {"role": "user", "content": text}, **fields}


def say(text):
    content = [{"type": "text", "text": text}]
    return {"type": "assistant", "timestamp": IN_PERIOD, "message": {"role": "assistant", "content": content}}


def queued(prompt, mode):
    attachment = {"type": "queued_command", "prompt": prompt, "commandMode": mode}
    return {"type": "attachment", "timestamp": IN_PERIOD, "attachment": attachment}


def rejected(content, **fields):
    return user([{"type": "tool_result", "tool_use_id": "t", "content": content, "is_error": True}], **fields)


REJECTION = "The user doesn't want to proceed with this tool use. The tool use was rejected (eg. if it was a file edit, the new_string was NOT written to the file). "


class Machine:
    """1 つの projects ディレクトリと、その端末にあるリポジトリ。"""

    def __init__(self, base: Path):
        self.base = base
        self.projects = base / "projects"
        self.projects.mkdir()
        self.repo = self.add_repo("app")

    def add_repo(self, name: str) -> Path:
        path = self.base / name
        path.mkdir()
        self.git(path, "init", "-q", "-b", "main")
        return path

    def git(self, cwd: Path, *args: str) -> None:
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(["git", *identity, *args], cwd=cwd, check=True, capture_output=True)

    def session(self, name: str, *records, cwd: Path | None = None, directory: str | None = None) -> Path:
        cwd = cwd or self.repo
        path = self.projects / (directory or project_name(cwd)) / f"{name}.jsonl"
        path.parent.mkdir(exist_ok=True)
        common = {"sessionId": name, "cwd": str(cwd), "entrypoint": "cli"}
        path.write_text("".join(json.dumps({**common, **r}) + "\n" for r in records), encoding="utf-8")
        return path

    def run(self, *args, cwd: Path | None = None, session: str = "") -> subprocess.CompletedProcess[str]:
        command = [sys.executable, SCRIPT, "--projects-dir", self.projects]
        command += ["--since", "2026-12-01", "--until", "2026-12-14", *args]
        env = {**os.environ, "TZ": "UTC", "CLAUDE_CODE_SESSION_ID": session}
        return subprocess.run(
            command, cwd=cwd or self.repo, env=env, capture_output=True, encoding="utf-8", check=False
        )

    def out(self, *args, **kwargs) -> str:
        done = self.run(*args, **kwargs)
        assert done.returncode == 0, done.stderr
        return done.stdout


@pytest.fixture
def machine(tmp_path: Path) -> Machine:
    return Machine(tmp_path.resolve())


def test_shows_scope_and_utterances_with_surrounding_replies(machine):
    path = machine.session(
        "s1",
        user("関数を足して"),
        say("古い返答"),
        say("pytest を実行します"),
        user("uv run で回して"),
        say("直しました"),
    )
    machine.session("s2", user("別の会話"))
    out = machine.out()
    assert "対象: 2 セッション、利用者の発言 3 件" in out
    assert "2026-12-01 〜 2026-12-14" in out
    assert str(path) in out
    assert out.index("pytest を実行します") < out.index("uv run で回して") < out.index("直しました")


def test_period_includes_both_ends(machine):
    machine.session(
        "s1",
        user("前日", "2026-11-30T23:59:59.000Z"),
        user("初日", "2026-12-01T00:00:00.000Z"),
        user("最終日", "2026-12-14T23:59:59.000Z"),
        user("翌日", "2026-12-15T00:00:00.000Z"),
    )
    out = machine.out()
    assert "初日" in out
    assert "最終日" in out
    assert "前日" not in out
    assert "翌日" not in out


def test_other_repositories_are_read_only_when_named(machine):
    other = machine.add_repo("app-other")
    machine.session("mine", user("こちらの発言"))
    machine.session("theirs", user("よその発言"), cwd=other)
    out = machine.out()
    assert "こちらの発言" in out
    assert "よその発言" not in out
    named = machine.out("--repo", other)
    assert "よその発言" in named
    assert "こちらの発言" not in named
    both = machine.out("--repo", machine.repo, "--repo", other)
    assert "対象: 2 セッション" in both
    assert "決められない置き場所 0 件" in both


def test_repository_sharing_the_directory_name_is_excluded(machine):
    # projects の名前は英数字以外を - にするので、app.x と app-x は同じディレクトリに入る。
    mine, theirs = machine.add_repo("app.x"), machine.add_repo("app-x")
    machine.session("mine", user("こちらの発言"), cwd=mine)
    machine.session("theirs", user("よその発言"), cwd=theirs)
    out = machine.out(cwd=mine)
    assert "こちらの発言" in out
    assert "よその発言" not in out


def test_worktrees_belong_to_the_repository(machine):
    machine.git(machine.repo, "commit", "-q", "--allow-empty", "-m", "x")
    outside = machine.base / "elsewhere"
    machine.git(machine.repo, "worktree", "add", "-q", str(outside))
    machine.session("main", user("本体の発言"))
    machine.session("outside", user("外の worktree の発言"), cwd=outside)
    machine.session("removed", user("消した worktree の発言"), cwd=machine.repo / ".claude/worktrees/feat/x")
    for cwd in (machine.repo, outside):
        assert "対象: 3 セッション" in machine.out(cwd=cwd)


def test_child_and_current_sessions_are_excluded(machine):
    machine.session("s1", user("人の発言"))
    machine.session("child", user("子への依頼", entrypoint="sdk-cli"))
    machine.session("current", user("今の発言"))
    out = machine.out(session="current")
    assert "人の発言" in out
    assert "子への依頼" not in out
    assert "今の発言" not in out


def test_copied_utterances_count_once(machine):
    machine.session("s1", user("やり直して"), user("やり直して", "2026-12-10T10:00:00.000Z"))
    machine.session(
        "s2",
        user("やり直して"),
        user("やり直して", "2026-12-10T10:00:00.000Z"),
        user("続きの発言", "2026-12-11T09:00:00.000Z"),
    )
    assert "対象: 2 セッション、利用者の発言 3 件" in machine.out()


@pytest.mark.parametrize(
    "record",
    [
        user("混ざりもの", isMeta=True),
        user("混ざりもの", isSidechain=True),
        user("混ざりもの", isCompactSummary=True),
        user("混ざりもの", origin={"kind": "task-notification"}),
        user("[Request interrupted by user] 混ざりもの"),
        user('<teammate-message teammate_id="a">混ざりもの</teammate-message>'),
        rejected("the user said:\n混ざりもの"),
        user([{"type": "text", "text": "<system-reminder>混ざりもの</system-reminder>"}]),
        user("<task-notification>混ざりもの</task-notification>"),
        user("<local-command-stdout>混ざりもの</local-command-stdout>"),
        user("<bash-stdout>混ざりもの</bash-stdout><bash-stderr></bash-stderr>"),
        user("<system-reminder>混ざりもの</system-reminder>"),
        user([{"type": "tool_result", "tool_use_id": "t", "content": "混ざりもの"}]),
        queued("混ざりもの", "task-notification"),
    ],
)
def test_records_not_typed_by_the_user_are_skipped(machine, record):
    machine.session("s1", user("本物の発言"), record)
    out = machine.out()
    assert "利用者の発言 1 件" in out
    assert "混ざりもの" not in out


@pytest.mark.parametrize(
    ("record", "expected"),
    [
        (user([{"type": "text", "text": "ブロックの発言"}]), "ブロックの発言"),
        (user("発言<system-reminder>注記</system-reminder>の続き"), "発言の続き"),
        (
            user(
                "<command-message>craft:mode</command-message>\n<command-name>/craft:mode</command-name>\n"
                "<command-args>#1 を直して</command-args>"
            ),
            "/craft:mode #1 を直して",
        ),
        (user("<bash-input>git status</bash-input>"), "! git status"),
        (
            rejected(f"{REJECTION}To tell you how to proceed, the user said:\nuv run で回して"),
            "利用者: uv run で回して",
        ),
        (queued("割り込みの訂正", "prompt"), "割り込みの訂正"),
    ],
)
def test_forms_of_utterances(machine, record, expected):
    machine.session("s1", record)
    out = machine.out()
    assert "利用者の発言 1 件" in out
    assert expected in out


def test_broken_lines_are_counted_and_skipped(machine):
    path = machine.session("s1", user("読める発言"))
    with path.open("a", encoding="utf-8") as f:
        f.write('{"type": "user", "mess')
    out = machine.out()
    assert "読める発言" in out
    assert "読めない行 1 件" in out


def test_long_text_is_cut_with_a_mark(machine):
    machine.session("s1", user("あ" * 5000))
    out = machine.out()
    assert len(out) < 3000
    assert "省略" in out


def test_missing_projects_directory_asks_for_access(machine):
    machine.projects.rmdir()
    done = machine.run()
    assert done.returncode == 3
    assert f"/add-dir {machine.projects}" in done.stderr


def test_unreadable_transcript_is_reported(machine):
    machine.session("s1", user("読める発言"))
    path = machine.session("s2", user("読めない発言"))
    path.chmod(0)
    if os.access(path, os.R_OK):
        pytest.skip("root では権限を外しても読める")
    out = machine.out()
    assert "対象: 1 セッション" in out
    assert "読めないファイル 1 件" in out


def test_reversed_period_is_an_argument_error(machine):
    done = machine.run("--since", "2026-12-20")
    assert done.returncode == 2
    assert "--since が --until より後" in done.stderr


def test_reply_between_two_utterances_is_shown_once(machine):
    machine.session("s1", user("最初"), say("間の返答"), user("次"))
    assert machine.out().count("間の返答") == 1


def test_files_untouched_since_before_the_period_are_not_opened(machine):
    path = machine.session("s1", user("期間の発言"))
    os.utime(path, (0, 0))
    out = machine.out()
    assert "対象: 0 セッション" in out
    assert "更新が期間の前に終わっていた 1 セッション" in out


def test_named_path_outside_a_repository_is_an_argument_error(machine):
    assert machine.run("--repo", machine.projects).returncode == 2


def test_utterances_made_in_another_repository_are_excluded(machine):
    other = machine.add_repo("other")
    machine.session(
        "s1",
        user("こちらの発言"),
        user("よその期間外の発言", "2026-11-01T00:00:00.000Z", cwd=str(other)),
        user("よその発言", cwd=str(other)),
        {**say("よその返答"), "cwd": str(other)},
        user("戻った発言"),
    )
    out = machine.out()
    assert "対象: 1 セッション、利用者の発言 2 件" in out
    assert "よその" not in out
    assert "リポジトリの外に移った後の発言 1 件" in out


def test_nothing_readable_asks_for_access(machine):
    path = machine.session("s1", user("読めない発言"))
    path.chmod(0)
    if os.access(path, os.R_OK):
        pytest.skip("root では権限を外しても読める")
    done = machine.run()
    assert done.returncode == 3
    assert f"/add-dir {machine.projects}" in done.stderr


@pytest.mark.parametrize("line", ["[]", '{"type": "user"}', '{"type": "user", "message": {"content": "x"}}'])
def test_lines_of_unknown_shape_are_counted_and_skipped(machine, line):
    path = machine.session("s1", user("読める発言"))
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    out = machine.out()
    assert "読める発言" in out
    assert "読めない行 1 件" in out


def test_long_paths_are_found_by_their_shortened_name(machine):
    # 変換後の名前が 200 字を超えると、Claude Code は 200 字に切ってハッシュを付ける。
    machine.git(machine.repo, "commit", "-q", "--allow-empty", "-m", "x")
    cwd = machine.base / ("x" * 100) / ("y" * 100)
    machine.git(machine.repo, "worktree", "add", "-q", str(cwd))
    machine.session("s1", user("長いパスの発言"), cwd=cwd, directory=project_name(cwd)[:200] + "-abc123")
    assert "長いパスの発言" in machine.out()


def test_readable_but_empty_period_is_not_an_access_problem(machine):
    machine.session("s1", user("期間外", "2026-11-01T00:00:00.000Z"))
    path = machine.session("s2", user("読めない発言"))
    path.chmod(0)
    if os.access(path, os.R_OK):
        pytest.skip("root では権限を外しても読める")
    assert "対象: 0 セッション" in machine.out()


def test_repository_with_a_separate_git_directory(machine):
    work = machine.base / "work"
    machine.git(machine.base, "init", "-q", "--separate-git-dir", str(machine.base / "store.git"), str(work))
    machine.session("s1", user("分けたリポジトリの発言"), cwd=work)
    out = machine.out(cwd=work)
    assert "分けたリポジトリの発言" in out
    assert f"リポジトリ: {work}" in out


def test_broken_characters_do_not_stop_the_output(machine):
    machine.session("s1", user("途中で切れた絵文字\ud83d"), user("次の発言"))
    assert "次の発言" in machine.out()


def test_instruction_on_rejection_survives_an_attached_reminder(machine):
    record = rejected(f"{REJECTION}To tell you how to proceed, the user said:\nuv run で回して")
    record["message"]["content"].append({"type": "text", "text": "<system-reminder>注記</system-reminder>"})
    machine.session("s1", record)
    assert "利用者: uv run で回して" in machine.out()


def test_reply_to_a_child_prompt_is_not_attributed_to_the_user(machine):
    machine.session("s1", user("人の発言"), user("子への依頼", entrypoint="sdk-cli"), say("子への返答"))
    assert "子への返答" not in machine.out()

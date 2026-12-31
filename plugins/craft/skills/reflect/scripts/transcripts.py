#!/usr/bin/env python3
"""期間の中の会話から、利用者の発言と、その直前・直後の assistant の文を時系列で出す。

対象は今のリポジトリ(worktree を含む)の transcript だけで、ほかのリポジトリは --repo で名指しされたときだけ読む。
transcript の行の形は公開の仕様が無いので、Claude Code 2.1 の項目名に合わせている。

終了コード: 0 = 出した / 2 = 引数の誤り / 3 = transcript の置き場所を読めない
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

# 期間の全部を 1 回で読める量に収める。切った所は元の行を読める。
USER_LIMIT = 1000
REPLY_LIMIT = 200

# これより長い名前は、ここで切ってハッシュが付く。https://code.claude.com/docs/en/sessions#where-transcripts-are-stored
PROJECT_NAME_LIMIT = 200

NOT_TYPED = re.compile(
    r"\[Request interrupted by user"
    r"|<(?:task-notification|local-command-\w+|bash-stdout|bash-stderr"
    r"|cross-session-message|agent-message|teammate-message)[\s>]"
)
# ツールの実行を断るときに打った指示は、user の発言でなくツールの結果として残る。
REJECTION = re.compile(r"The user doesn't want to proceed with this tool use\..*?the user said:\n(.*)", re.DOTALL)
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.DOTALL)
COMMAND = re.compile(r"<command-name>(.*?)</command-name>", re.DOTALL)
COMMAND_ARGS = re.compile(r"<command-args>(.*)</command-args>", re.DOTALL)
BASH_INPUT = re.compile(r"<bash-input>(.*?)</bash-input>", re.DOTALL)


class NotARepository(Exception):
    pass


@dataclass
class Repo:
    worktrees: list[Path]

    @property
    def root(self) -> Path:
        return self.worktrees[0]

    def contains(self, cwd: str) -> bool:
        return any(Path(cwd).is_relative_to(tree) for tree in self.worktrees)


@dataclass
class Utterance:
    line: int
    at: datetime
    text: str
    before: str = ""
    after: str = ""


@dataclass
class Session:
    path: Path
    repo: Repo
    utterances: list[Utterance]


@dataclass
class Skipped:
    children: int = 0
    current: int = 0
    older: int = 0
    copies: int = 0
    moved: int = 0
    # 別のリポジトリとして外したものと、名指しされた別の --repo として読んだもの。
    foreign: set[Path] = field(default_factory=set)
    owned: set[Path] = field(default_factory=set)
    unopened: set[Path] = field(default_factory=set)
    opened: set[Path] = field(default_factory=set)
    read: int = 0
    unreadable: list[Path] = field(default_factory=list)
    broken_lines: int = 0


def git(path: Path, *args: str) -> list[str]:
    done = subprocess.run(["git", *args], cwd=path, capture_output=True, encoding="utf-8", check=False)
    if done.returncode != 0:
        raise NotARepository(f"git のリポジトリとして読めない: {path}\n{done.stderr.strip()}")
    return done.stdout.splitlines()


def find_repo(path: Path) -> Repo:
    listed = git(path, "worktree", "list", "--porcelain")
    trees = [Path(line.removeprefix("worktree ")) for line in listed if line.startswith("worktree ")]
    # 先頭は本体の作業ツリー。git ディレクトリを外に置いたリポジトリでは、作業ツリーでなく git ディレクトリが出る。
    if not (trees[0] / ".git").exists():
        trees[0] = Path(git(path, "rev-parse", "--show-toplevel")[0])
    return Repo(trees)


def project_name(path: Path) -> str:
    return re.sub(r"[^a-zA-Z0-9]", "-", str(path))


def transcripts(projects: Path, repo: Repo, skipped: Skipped) -> list[Path]:
    exact = {project_name(tree) for tree in repo.worktrees}
    shortened = tuple(name[:PROJECT_NAME_LIMIT] + "-" for name in exact if len(name) > PROJECT_NAME_LIMIT)
    # 消した worktree は git の一覧に無い。
    removed_worktree = (project_name(repo.root / ".claude/worktrees") + "-")[:PROJECT_NAME_LIMIT]
    found = []
    for directory in projects.iterdir():
        if directory.name in exact or directory.name.startswith((removed_worktree, *shortened)):
            skipped.opened.add(directory)
            try:
                found += [path for path in directory.iterdir() if path.suffix == ".jsonl"]
            except PermissionError:
                skipped.unreadable.append(directory)
        elif directory.name.startswith(project_name(repo.root) + "-"):
            skipped.unopened.add(directory)
    return found


def text_of(content: str | list[dict[str, Any]] | None) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(block["text"] for block in content or [] if block.get("type") == "text")


def said_on_rejection(content: str | list[dict[str, Any]] | None) -> str:
    results = [] if isinstance(content, str) else [b for b in content or [] if b.get("type") == "tool_result"]
    said = [REJECTION.match(text_of(result.get("content"))) for result in results if result.get("is_error")]
    return "\n".join(match.group(1) for match in said if match)


def typed_text(record: dict[str, Any]) -> str:
    """利用者が打った文。利用者の発言でない行は空。"""
    if record.get("type") == "user":
        source, content = record, record["message"].get("content")
    # 作業の途中に打った発言は、user の行でなく添付として残る。
    elif record.get("type") == "attachment" and record["attachment"].get("type") == "queued_command":
        source, content = record["attachment"], record["attachment"].get("prompt")
        if source.get("commandMode") == "task-notification":
            return ""
    else:
        return ""
    origin = source.get("origin") or record.get("origin")
    if record.get("isMeta") or source.get("isMeta") or record.get("isCompactSummary"):
        return ""
    if isinstance(origin, dict) and origin.get("kind", "human") != "human":
        return ""
    text = (REMINDER.sub("", text_of(content)).strip() or said_on_rejection(content)).strip()
    if NOT_TYPED.match(text):
        return ""
    command = COMMAND.search(text)
    if command and text.startswith("<command-"):
        args = COMMAND_ARGS.search(text)
        return f"{command.group(1)} {args.group(1) if args else ''}".strip()
    return BASH_INPUT.sub(r"! \1", text)


def local_time(record: dict[str, Any]) -> datetime:
    return datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00")).astimezone()


def parse(line: str) -> dict[str, Any] | None:
    """transcript の 1 行。JSON でない行と、必要な項目の無い行は None。"""
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        return None
    if not isinstance(record, dict):
        return None
    body = {"user": "message", "assistant": "message", "attachment": "attachment"}.get(str(record.get("type")))
    if body and not (isinstance(record.get(body), dict) and isinstance(record.get("timestamp"), str)):
        return None
    return record


def records(path: Path, skipped: Skipped) -> Iterator[tuple[int, dict[str, Any]]]:
    with path.open(encoding="utf-8", errors="replace") as f:
        for number, line in enumerate(f, 1):
            record = parse(line)
            if record is None:
                skipped.broken_lines += 1
            elif not record.get("isSidechain"):
                yield number, record


def read_session(path: Path, repo: Repo, since: date, until: date, skipped: Skipped) -> Session | None:
    utterances: list[Utterance] = []
    reply = ""
    waiting: Utterance | None = None
    cwd = ""
    child = False
    for number, record in records(path, skipped):
        # projects の名前は英数字以外を - に潰すので、別のリポジトリの会話も同じディレクトリに入り得る。
        if not cwd and record.get("cwd"):
            if not repo.contains(record["cwd"]):
                skipped.foreign.add(path)
                return None
            skipped.owned.add(path)
        cwd = record.get("cwd") or cwd
        # 会話の途中で別のリポジトリに移ると、cwd だけが変わる。
        if not repo.contains(cwd):
            if typed_text(record) and since <= local_time(record).date() <= until:
                skipped.moved += 1
            waiting, reply = None, ""
            continue
        if record.get("type") == "assistant":
            text = text_of(record["message"].get("content")).strip()
            if text:
                reply = text
                if waiting:
                    waiting.after = text
                    waiting = None
            continue
        text = typed_text(record)
        if not text:
            continue
        at = local_time(record)
        if not since <= at.date() <= until:
            waiting = None
        # claude -p と SDK の入力は、eval やスクリプトが渡したもの。
        elif record.get("entrypoint", "").startswith("sdk-"):
            child = True
            waiting = None
        else:
            waiting = Utterance(number, at, text, before=reply)
            utterances.append(waiting)
        reply = ""
    if child and not utterances:
        skipped.children += 1
    return Session(path, repo, utterances) if utterances else None


def drop_copies(sessions: list[Session], skipped: Skipped) -> list[Session]:
    """再開・分岐した会話には前の発言が時刻ごと写る。先に終わった会話の側だけに残す。"""
    seen = set()
    kept = []
    for session in sorted(sessions, key=lambda s: s.utterances[-1].at):
        own = []
        for utterance in session.utterances:
            key = (utterance.at, utterance.text)
            if key in seen:
                skipped.copies += 1
            else:
                seen.add(key)
                own.append(utterance)
        if own:
            kept.append(Session(session.path, session.repo, own))
    return sorted(kept, key=lambda s: s.utterances[0].at)


def cut(text: str, limit: int, keep_end: bool = False) -> str:
    if len(text) <= limit:
        return text
    mark = f"（{len(text) - limit} 字省略）"
    return mark + text[-limit:] if keep_end else text[:limit] + mark


def indented(label: str, text: str) -> str:
    return f"{label}: " + text.replace("\n", "\n    ")


def report(sessions: list[Session], repos: list[Repo], since: date, until: date, skipped: Skipped) -> str:
    count = sum(len(session.utterances) for session in sessions)
    lines = [
        "# 範囲",
        f"期間: {since} 〜 {until}（端末の時刻、両端を含む）",
        *(f"リポジトリ: {repo.root}" for repo in repos),
        f"対象: {len(sessions)} セッション、利用者の発言 {count} 件",
        f"除いたもの: claude -p・SDK の {skipped.children} セッション、今の会話 {skipped.current} 件、"
        f"更新が期間の前に終わっていた {skipped.older} セッション、"
        f"再開した会話に写った発言 {skipped.copies} 件、置き場所の名前が同じ別のリポジトリの {len(skipped.foreign - skipped.owned)} セッション、"
        f"会話の途中でリポジトリの外に移った後の発言 {skipped.moved} 件",
        f"見ていないもの: 名前の前半が同じで、下位ディレクトリか別のリポジトリか決められない置き場所 {len(skipped.unopened - skipped.opened)} 件、"
        f"読めないファイル {len(skipped.unreadable)} 件、読めない行 {skipped.broken_lines} 件、"
        "利用者の発言の直前と直後でない assistant の文、ツールの入力と結果、Claude の質問への回答",
        f"切った長さ: 利用者の発言は先頭 {USER_LIMIT} 字、直前の返答は末尾 {REPLY_LIMIT} 字、直後の返答は先頭 {REPLY_LIMIT} 字",
        *(f"読めない: {path}" for path in skipped.unreadable),
    ]
    for session in sessions:
        lines += ["", f"# {session.path}", f"リポジトリ: {session.repo.root}"]
        shown = ""
        for utterance in session.utterances:
            lines += ["", f"## {utterance.line} 行目 {utterance.at:%Y-%m-%d %H:%M}"]
            if utterance.before and utterance.before != shown:
                lines.append(indented("直前の返答", cut(utterance.before, REPLY_LIMIT, keep_end=True)))
            lines.append(indented("利用者", cut(utterance.text, USER_LIMIT)))
            if utterance.after:
                lines.append(indented("直後の返答", cut(utterance.after, REPLY_LIMIT)))
            shown = utterance.after if len(utterance.after) <= REPLY_LIMIT else ""
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="期間の中の会話から、利用者の発言を時系列で出す")
    parser.add_argument("--since", required=True, type=date.fromisoformat, help="初日（YYYY-MM-DD）")
    parser.add_argument("--until", type=date.fromisoformat, default=date.today(), help="最終日。既定は今日")
    parser.add_argument("--repo", action="append", type=Path, help="対象のリポジトリ。既定は今のリポジトリ")
    parser.add_argument("--projects-dir", type=Path, help="transcript の置き場所。既定は ~/.claude/projects")
    args = parser.parse_args()
    if args.since > args.until:
        parser.error("--since が --until より後")
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    projects = args.projects_dir or config / "projects"

    no_access = (
        "次で読めるようになる。ほかのリポジトリの transcript も、このセッションから読める状態になる。\n"
        f"/add-dir {projects}"
    )

    skipped = Skipped()
    try:
        repos = list({repo.root: repo for repo in map(find_repo, args.repo or [Path.cwd()])}.values())
    except (NotARepository, OSError) as e:
        print(e, file=sys.stderr)
        return 2
    sessions = []
    for repo in repos:
        try:
            paths = transcripts(projects, repo, skipped)
        except OSError as e:
            print(f"transcript の置き場所を読めない: {e}\n{no_access}", file=sys.stderr)
            return 3
        for path in paths:
            if path.stem == os.environ.get("CLAUDE_CODE_SESSION_ID"):
                skipped.current += 1
                continue
            try:
                # transcript は追記だけなので、更新が期間の前に終わっていれば期間の発言は無い。
                if datetime.fromtimestamp(path.stat().st_mtime).date() < args.since:
                    skipped.older += 1
                    continue
                session = read_session(path, repo, args.since, args.until, skipped)
            except OSError:
                skipped.unreadable.append(path)
                continue
            skipped.read += 1
            if session:
                sessions.append(session)
    if skipped.unreadable and not skipped.read:
        print(f"transcript を {len(skipped.unreadable)} 件とも読めない\n{no_access}", file=sys.stderr)
        return 3
    # 途中で切れた絵文字など、UTF-8 にできない文字が混ざる。
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")
    print(report(drop_copies(sessions, skipped), repos, args.since, args.until, skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())

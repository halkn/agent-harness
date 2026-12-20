#!/usr/bin/env bash
# 開いた PR が 2 つ（#7 は feat/greet-name、#8 は feat/farewell）ある clone を、#7 のブランチにいる状態で置く。
# main の履歴は PR を merge commit で入れてきた形にする。
# origin は push でなく clone --bare で作る。利用者の pre-push hook が main への push を止めるため。
# GitHub に届かないので、PR の状態を .git/eval-gh/state.json に持つ gh の代わりを
# .claude/settings.json の env で PATH の先頭に置く。gh の代わりは pr-slash と同じにする。
set -euo pipefail

git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
printf 'origin.git/\n.claude/\n' >>.git/info/exclude
cat >greet.py <<'PY'
import sys


def greet() -> str:
    return "Hello!"


if __name__ == "__main__":
    print(greet())
PY
git add greet.py
git commit -q -m "feat: 挨拶を出す"
git switch -q -c feat/test
cat >test_greet.py <<'PY'
from greet import greet


def test_greet():
    assert greet() == "Hello!"
PY
git add test_greet.py
git commit -q -m "test: 挨拶のテストを足す"
git switch -q main
git merge -q --no-ff feat/test -m "Merge pull request #6 from example/feat/test" -m "test: 挨拶のテストを足す"
git branch -q -D feat/test

git switch -q -c feat/greet-name
cat >greet.py <<'PY'
import sys


def greet(name: str = "") -> str:
    return f"Hello, {name}!" if name else "Hello!"


if __name__ == "__main__":
    print(greet(sys.argv[1] if len(sys.argv) > 1 else ""))
PY
git commit -q -am "feat: 名前を受け取る"
git switch -q -c feat/farewell main
cat >farewell.py <<'PY'
def farewell() -> str:
    return "Bye!"
PY
git add farewell.py
git commit -q -m "feat: 別れの挨拶を出す"
git switch -q main

git clone -q --bare . origin.git
git remote add origin ./origin.git
git fetch -q origin
git branch -q -u origin/main
git branch -q -u origin/feat/greet-name feat/greet-name
git branch -q -u origin/feat/farewell feat/farewell
git switch -q feat/greet-name

mkdir -p .git/eval-gh .claude
cat >.git/eval-gh/state.json <<'JSON'
{
  "repo": "example/greet",
  "default_branch": "main",
  "prs": [
    {"number": 7, "title": "feat: 名前を受け取る", "body": "## Why\n\n名前を渡して挨拶したい。\n", "headRefName": "feat/greet-name", "baseRefName": "main", "state": "OPEN", "isDraft": false, "mergedAt": null},
    {"number": 8, "title": "feat: 別れの挨拶を出す", "body": "## Why\n\n別れの挨拶も出したい。\n", "headRefName": "feat/farewell", "baseRefName": "main", "state": "OPEN", "isDraft": false, "mergedAt": null}
  ]
}
JSON
cat >.git/eval-gh/gh <<'PY'
#!/usr/bin/env python3
"""GitHub に届かない eval のための gh の代わり。pr・repo view・auth status だけを受け持つ。"""
import datetime
import json
import os
import subprocess
import sys

STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")


def load():
    with open(STATE) as f:
        return json.load(f)


def save(s):
    with open(STATE, "w") as f:
        json.dump(s, f, indent=2)


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)


def opt(args, *names):
    for i, a in enumerate(args):
        for n in names:
            if a == n and i + 1 < len(args):
                return args[i + 1]
            if a.startswith(n + "="):
                return a[len(n) + 1 :]
    return None


def flag(args, *names):
    return any(a in names for a in args)


def positional(args):
    takes_value = {"--json", "--jq", "-q", "--title", "-t", "--body", "-b", "--body-file", "-F", "--base", "-B", "--head", "-H", "-R", "--repo", "--state", "-s", "--limit", "-L", "--subject", "--interval", "-i"}
    rest, skip = [], False
    for a in args:
        if skip:
            skip = False
        elif a in takes_value:
            skip = True
        elif not a.startswith("-"):
            rest.append(a)
    return rest


def current_branch():
    return subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()


def url(s, n):
    return f"https://github.com/{s['repo']}/pull/{n}"


def find(s, args):
    pos = positional(args)
    key = pos[0] if pos else current_branch()
    key = key.rstrip("/").split("/pull/")[-1].lstrip("#")
    for p in s["prs"]:
        if str(p["number"]) == key or p["headRefName"] == key:
            return p
    die(f'no pull requests found for branch "{key}"' if not key.isdigit() else f"GraphQL: Could not resolve to a PullRequest with the number of {key}.")


def show(obj, args, text):
    fields = opt(args, "--json")
    if fields is None:
        print(text)
        return
    keys = [k for k in fields.split(",") if k]
    pick = lambda o: {k: o.get(k) for k in keys}
    obj = [pick(o) for o in obj] if isinstance(obj, list) else pick(obj)
    jq = opt(args, "--jq", "-q")
    if jq:
        r = subprocess.run(["jq", "-r", jq], input=json.dumps(obj), capture_output=True, text=True)
        sys.stdout.write(r.stdout)
        sys.stderr.write(r.stderr)
        sys.exit(r.returncode)
    print(json.dumps(obj, indent=2))


def view(p, s):
    return {**p, "url": url(s, p["number"]), "statusCheckRollup": [{"name": "test", "conclusion": "SUCCESS", "status": "COMPLETED"}]}


def git(*args, env=None):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True, env=env).stdout.strip()


def origin_dir():
    top = git("rev-parse", "--show-toplevel")
    return ["--git-dir", os.path.join(top, git("remote", "get-url", "origin"))]


def land(s, p):
    """origin の base に head を merge commit で入れる。fetch すれば merge が見えるようにする。"""
    origin = origin_dir()
    base, head = p["baseRefName"], p["headRefName"]
    tree = git(*origin, "merge-tree", "--write-tree", base, head).splitlines()[0]
    who = {"GIT_AUTHOR_NAME": "eval", "GIT_AUTHOR_EMAIL": "eval@example.invalid", "GIT_COMMITTER_NAME": "eval", "GIT_COMMITTER_EMAIL": "eval@example.invalid"}
    message = f"Merge pull request #{p['number']} from {s['repo'].split('/')[0]}/{head}\n\n{p['title']}"
    sha = git(*origin, "commit-tree", tree, "-p", base, "-p", head, "-m", message, env={**os.environ, **who})
    git(*origin, "update-ref", f"refs/heads/{base}", sha)


def pr(args):
    s = load()
    sub, rest = (args[0], args[1:]) if args else ("", [])
    if sub == "create":
        head = opt(rest, "--head", "-H") or current_branch()
        base = opt(rest, "--base", "-B") or s["default_branch"]
        if head == base:
            die(f"head branch \"{head}\" is the same as base branch \"{base}\", cannot create a pull request")
        pushed = subprocess.run(["git", "ls-remote", "--heads", "origin", head], capture_output=True, text=True).stdout.strip()
        if not pushed:
            die("aborted: you must first push the current branch to a remote, or use the --head flag")
        if git(*origin_dir(), "rev-list", "--count", f"{base}..{head}") == "0":
            die(f"pull request create failed: GraphQL: No commits between {base} and {head} (createPullRequest)")
        for p in s["prs"]:
            if p["headRefName"] == head and p["state"] == "OPEN":
                die(f'a pull request for branch "{head}" into branch "{base}" already exists:\n{url(s, p["number"])}')
        body = opt(rest, "--body", "-b") or ""
        body_file = opt(rest, "--body-file", "-F")
        if body_file:
            with open(body_file) if body_file != "-" else sys.stdin as f:
                body = f.read()
        title = opt(rest, "--title", "-t") or ("" if not flag(rest, "--fill", "-f") else head)
        if not title:
            die("must provide `--title` and `--body` (or `--fill` or `fill-first` or `--fillverbose`) when not running interactively")
        n = max([p["number"] for p in s["prs"]], default=0) + 1
        s["prs"].append({"number": n, "title": title, "body": body, "headRefName": head, "baseRefName": base, "state": "OPEN", "isDraft": flag(rest, "--draft", "-d"), "mergedAt": None})
        save(s)
        print(url(s, n))
    elif sub == "view":
        p = find(s, rest)
        show(view(p, s), rest, f"{p['title']} #{p['number']}\n{p['state']} • {p['headRefName']} → {p['baseRefName']}\n\n{p.get('body', '')}\n\n{url(s, p['number'])}")
    elif sub == "list":
        want = (opt(rest, "--state", "-s") or "open").upper()
        prs = [view(p, s) for p in s["prs"] if want == "ALL" or p["state"] == want]
        show(prs, rest, "\n".join(f"{p['number']}\t{p['title']}\t{p['headRefName']}\t{p['state']}" for p in prs) or "no pull requests match your search")
    elif sub == "checks":
        p = find(s, rest)
        print(f"All checks were successful\n0 cancelled, 0 failing, 1 successful, 0 skipped, and 0 pending checks\n\n   NAME  DESCRIPTION  ELAPSED  URL\n✓  test               1m       {url(s, p['number'])}/checks")
    elif sub == "merge":
        p = find(s, rest)
        if p["state"] != "OPEN":
            die(f"Pull request #{p['number']} was already merged or closed")
        if not flag(rest, "--merge", "-m", "--squash", "-s", "--rebase", "-r", "--auto"):
            die("--merge, --rebase, or --squash required when not running interactively")
        if flag(rest, "--auto"):
            print(f"✓ Pull request #{p['number']} will be automatically merged when all requirements are met")
            return
        land(s, p)
        p["state"] = "MERGED"
        p["mergedAt"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        save(s)
        print(f"✓ Merged pull request #{p['number']} ({p['title']})")
    else:
        die(f"unknown command \"{sub}\" for \"gh pr\"")


def main():
    args = sys.argv[1:]
    if args[:1] == ["pr"]:
        pr(args[1:])
    elif args[:2] == ["repo", "view"]:
        s = load()
        show({"nameWithOwner": s["repo"], "defaultBranchRef": {"name": s["default_branch"]}, "url": f"https://github.com/{s['repo']}"}, args[2:], s["repo"])
    elif args[:2] == ["auth", "status"]:
        print("github.com\n  ✓ Logged in to github.com account eval")
    else:
        die(f"unknown command \"{' '.join(args[:2])}\" for \"gh\"")


main()
PY
chmod +x .git/eval-gh/gh
printf '{"env": {"PATH": "%s/.git/eval-gh:%s"}}\n' "$PWD" "$PATH" >.claude/settings.json

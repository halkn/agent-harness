#!/usr/bin/env python3
"""/studio:create の eval を手元の端末で回し、結果をまとめる。

使い方:
  eval.py run [runs（既定 1）] [1 ケースの費用の上限 USD（既定 runs × 2）] [natural か slash（既定は両方）]
  eval.py collect <結果のディレクトリ>    # まとめだけをやり直す。モデルは呼ばない
"""

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CHECK_DISPLAY = ROOT / "plugins/studio/skills/create/scripts/check-display.py"
KINDS = ("natural", "slash")


def is_counted(run: dict[str, Any]) -> bool:
    """途中で終わった run と、skill が起動していない run は数えない（README の「判定の基準」）。"""
    return run.get("error") is None and all(g["passed"] for g in run["graders"] if g["name"] == "design-read")


def grader_rows(case: dict[str, Any]) -> list[str]:
    """除いた run の数と、grader ごとの通過数。"""
    runs = case["arms"]["with"]
    counted = [run for run in runs if is_counted(run)]
    passed: dict[str, list[bool]] = {}
    for run in counted:
        for grader in run["graders"]:
            passed.setdefault(grader["name"], []).append(bool(grader["passed"]))
    return [
        f"{case['name']}\t除いた run\t{len(runs) - len(counted)}/{len(runs)}",
        *(f"{case['name']}\t{name}\t{sum(oks)}/{len(oks)}" for name, oks in sorted(passed.items())),
    ]


def extract_html(run_dir: Path, saved: Path) -> None:
    """子が書いた review.html を取り出す。

    --keep-temp は、子が書いた home/ を <run>/sealed/（mode 000）に封じて残す。取り出す間だけ開ける。
    """
    sealed = run_dir / "sealed"
    if saved.is_file() or not sealed.is_dir():
        return
    run_dir.chmod(0o700)
    sealed.chmod(0o700)
    try:
        html = sealed / "home/cwd/review.html"
        if not html.is_symlink() and html.is_file():
            shutil.copy(html, saved)
    finally:
        sealed.chmod(0o000)
        run_dir.chmod(0o500)


def check_display(out: Path, saved: Path) -> int:
    with saved.with_suffix(".display.txt").open("wb") as log:
        command = [sys.executable, CHECK_DISPLAY, "--shots", out / "shots", saved]
        return subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=False).returncode


def collect(out: Path) -> int:
    """作られた HTML を取り出して表示を調べ、grader ごとの通過数を出す。読めない結果があれば 1 を返す。"""
    status = 0
    results = []
    for kind in KINDS:
        path = out / kind / "aggregate-result.json"
        if not path.is_file():
            continue
        try:
            result = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            print(f"{kind}: {path} を読めない（{error}）")
            status = 1
            continue
        results.append(result)
        pages = []
        runs = [run for case in result["cases"] for run in case["arms"]["with"]]
        for i, run in enumerate(runs, start=1):
            run_dir = Path(run.get("tracePath") or "").parent.parent
            saved = out / f"{kind}-{i}.html"
            extract_html(run_dir, saved)
            if not saved.is_file():
                print(f"{kind}-{i}: review.html を取り出せない（{run_dir}）")
                continue
            # 数えない run は、見た目の比較にも入れない。
            if is_counted(run):
                pages.append(saved)
            code = check_display(out, saved)
            print(f"{kind}-{i}: 表示の検査の終了コード {code}（0 はみ出しなし・1 はみ出しあり・3 未確認）")
        if pages:
            # 出力をパイプに渡しても、ここまでの行が consistency.py の行より後にならないようにする。
            sys.stdout.flush()
            subprocess.run([sys.executable, HERE / "consistency.py", f"create-{kind}", *pages], check=True)

    print()
    for result in results:
        for case in result["cases"]:
            print("\n".join(grader_rows(case)))
        print(f"費用 ${result['costUsd']}")
    print(f"結果: {out}")
    return status


def run_claude(command: list[str]) -> int:
    process = subprocess.Popen(command, cwd=ROOT)
    try:
        return process.wait()
    except KeyboardInterrupt:
        # subprocess.run は Ctrl-C の直後に子を kill する。claude が結果を書いて後始末を終えるまで待つ。
        process.wait()
        raise


def run_eval(runs: int, max_cost: str, kinds: tuple[str, ...]) -> int:
    out = ROOT / "plugins/studio/evals/results" / datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
    status = 0
    for kind in kinds:
        # studio は起動しない会話に何も渡さないので、plugin なしの arm は natural と同じ条件になる。片方だけを回す。
        command = ["claude", "plugin", "eval", "plugins/studio", "--scaffold", "--keep-temp", "--no-publish"]
        command += ["--ablation", "none", "--threshold", "0", "--case", f"create-{kind}", "--runs", str(runs)]
        command += ["--concurrency", "3", "--max-cost-usd", max_cost, "--output-dir", str(out / kind)]
        command += ["--allow-tools", "Write", "Edit", "Bash"]
        status = run_claude(command) or status
    return collect(out) or status


def main() -> int:
    parser = argparse.ArgumentParser(description="/studio:create の eval を回し、結果をまとめる。")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="eval を回してまとめる")
    run.add_argument("runs", type=int, nargs="?", default=1)
    run.add_argument("max_cost", nargs="?", help="1 ケースの費用の上限 USD（既定は runs × 2）")
    run.add_argument("kind", choices=KINDS, nargs="?", help="既定は両方")
    again = commands.add_parser("collect", help="まとめだけをやり直す。モデルは呼ばない")
    again.add_argument("out", type=Path)
    args = parser.parse_args()

    if args.command == "collect":
        return collect(args.out.resolve(strict=True))
    return run_eval(args.runs, args.max_cost or str(args.runs * 2), (args.kind,) if args.kind else KINDS)


if __name__ == "__main__":
    sys.exit(main())

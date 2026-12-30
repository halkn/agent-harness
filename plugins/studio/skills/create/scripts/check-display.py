#!/usr/bin/env python3
"""HTML を 360px・1280px の幅とライト・ダークで開き、横のはみ出しを調べる。

playwright-cli(無ければ Playwright 1.59 以降の `playwright cli`)でブラウザを動かす。
Node や Python の playwright を import せず CLI を呼ぶのは、手元とクラウドで入れ方が違っても同じに動かすため。

終了コード: 0 = はみ出しなし / 1 = はみ出しあり / 2 = 引数の誤り / 3 = 未確認(ブラウザを動かせない・検査が途中で落ちた)
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

WIDTHS = [360, 1280]
SCHEMES = ["light", "dark"]
COMMANDS = [["playwright-cli"], ["playwright", "cli"], ["npx", "--no-install", "playwright", "cli"]]
TIMEOUT = 60

# スクロールできる枠(.table など)や svg の中の要素は、ページをはみ出させないので除く。
# overflow: hidden は、はみ出しを隠して読めなくするだけなので除く理由にしない。
MEASURE = """() => {
  const width = document.documentElement.clientWidth;
  const clipped = el => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement)
      if (['auto', 'scroll'].includes(getComputedStyle(p).overflowX)) return true;
    return Boolean(el.ownerSVGElement);
  };
  const over = [...document.body.querySelectorAll('*')]
    .filter(el => el.getBoundingClientRect().right > width + 1 && !clipped(el))
    .map(el => {
      const name = el.id ? '#' + el.id : el.classList.length ? '.' + el.classList[0] : '';
      return el.tagName.toLowerCase() + name + ' right=' + Math.round(el.getBoundingClientRect().right);
    });
  return { viewport: innerWidth, width, scroll: document.documentElement.scrollWidth,
    dark: matchMedia('(prefers-color-scheme: dark)').matches, over: over.slice(0, 5) };
}"""


class Unverified(Exception):
    pass


def run(command: list[str]) -> str:
    try:
        result = subprocess.run(
            command, capture_output=True, encoding="utf-8", errors="replace", timeout=TIMEOUT, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Unverified(str(e)) from e
    if result.returncode != 0 or "### Error" in result.stdout:
        raise Unverified((result.stderr.strip() or result.stdout.strip())[:500])
    return result.stdout


def find_command() -> list[str]:
    for command in COMMANDS:
        if shutil.which(command[0]):
            try:
                run([*command, "--help"])
            except Unverified:
                continue
            return command
    raise Unverified("playwright-cli も、cli を持つ playwright(1.59 以降)も無い")


def measure(cli: list[str], width: int, scheme: str) -> dict:
    run([*cli, "resize", str(width), "900"])
    run([*cli, "set-color-scheme", scheme])
    output = run([*cli, "--raw", "eval", MEASURE])
    try:
        result, _ = json.JSONDecoder().raw_decode(output[output.index("{") :])
        actual = (result["viewport"], result["dark"])
        result["scroll"], result["width"], result["over"]
    except (ValueError, KeyError, TypeError) as e:
        raise Unverified(f"測った結果を読めない: {output[:200]!r}") from e
    if actual != (width, scheme == "dark"):
        raise Unverified(f"指定した表示にならない: 幅 {actual[0]}px・dark={actual[1]}")
    return result


def save_shot(cli: list[str], file: Path) -> None:
    file.parent.mkdir(parents=True, exist_ok=True)
    try:
        run([*cli, "screenshot", "--full-page", f"--filename={file}"])
    except Unverified as e:
        print(f"スクリーンショットを撮れない: {file.name}: {e}", file=sys.stderr)


def check(path: Path, shots: Path | None) -> bool:
    cli = [*find_command(), f"-s=studio-{os.getpid()}"]
    ok = True
    try:
        run([*cli, "open"])
        # playwright-cli の既定は file: を開かせない。制限を外さず、読んだ中身を空のページに渡す。
        content = json.dumps(path.read_text(encoding="utf-8"))
        run([*cli, "--raw", "run-code", f"async page => await page.setContent({content})"])
        for width in WIDTHS:
            for scheme in SCHEMES:
                result = measure(cli, width, scheme)
                if shots:
                    save_shot(cli, shots / f"{path.stem}-{width}-{scheme}.png")
                if result["scroll"] > result["width"] or result["over"]:
                    ok = False
                    detail = ", ".join(result["over"]) or f"scrollWidth={result['scroll']}"
                    print(f"NG {width}px {scheme}: 横にはみ出す: {detail}")
                else:
                    print(f"OK {width}px {scheme}")
    finally:
        with contextlib.suppress(Unverified):
            run([*cli, "close"])
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("html", type=Path)
    parser.add_argument("--shots", type=Path, help="スクリーンショットを置くディレクトリ")
    args = parser.parse_args()
    try:
        if not args.html.is_file():
            parser.error(f"ファイルが無い: {args.html}")
        return 0 if check(args.html, args.shots) else 1
    except Exception as e:  # noqa: BLE001  捕まえない例外の終了コードは 1 で、はみ出しありと区別が付かない
        if not isinstance(e, Unverified):
            traceback.print_exc()
        print(f"未確認: 表示を確かめられない: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())

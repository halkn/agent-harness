#!/usr/bin/env python3
"""dev-docs の決まりのうち、Markdown の文字から判定できるものを検査する。

問題があれば `パス:行: 内容` を出して終了コード 1、無ければ 0、引数の誤りは 2 で終わる。
"""

import argparse
import re
import sys
from pathlib import Path

ADO_DIAGRAMS = {
    "sequenceDiagram",
    "gantt",
    "graph",
    "classDiagram",
    "stateDiagram",
    "journey",
    "pie",
    "requirementDiagram",
    "gitGraph",
    "erDiagram",
    "timeline",
}
ADO_REPLACEMENT = {
    "flowchart": "graph で書く",
    "stateDiagram-v2": "stateDiagram で書く",
}
MAX_BOXES = 6

FENCE = re.compile(r"^\s*(```+|~~~+)\s*(\S*)")
HEADING = re.compile(r"^(#{1,6})\s")
POLITE = re.compile(r"(です|ます|ました|ません|ましょう|でしょう|ください)。")
INLINE_CODE = re.compile(r"`[^`]*`")

FLOW_SKIP = re.compile(r"^\s*(subgraph|end\b|classDef|class\s|style\s|linkStyle|click\s|direction\s|%%)")
SHAPES = [
    re.compile(r"\(\[[^\]]*\]\)"),
    re.compile(r"\[\[[^\]]*\]\]"),
    re.compile(r"\[\([^)]*\)\]"),
    re.compile(r"\(\([^)]*\)\)"),
    re.compile(r"\{\{[^}]*\}\}"),
    re.compile(r"\[[^\]]*\]"),
    re.compile(r"\([^)]*\)"),
    re.compile(r"\{[^}]*\}"),
    re.compile(r"(?<=\w)>[^\]]*\]"),
]
QUOTED = re.compile(r'"[^"]*"')
CLASS_SUFFIX = re.compile(r":::\w+")
# `a -- 文字 --> b`・`a -. 文字 .-> b`・`a == 文字 ==> b` の矢印の上の文字を、|文字| の形にそろえる。
TEXT_ON_ARROW = re.compile(r"(?<![-.=])(--|-\.|==)\s+([^|]+?)\s+(-{2,}[->xo]?|\.-+>?|={2,}>?)(?=\s|\w|$)")
ARROW = re.compile(r"<?(?:-{2,}[>xo]?|-\.+-[>xo]?|={2,}[>xo]?|~~~)")
EDGE_LABEL = re.compile(r"^\s*\|[^|]*\|")
NODE_ID = re.compile(r"[A-Za-z0-9_぀-ヿ一-鿿]+")
C4_ELEMENT = re.compile(
    r"^\s*(Person|System|SystemDb|SystemQueue|Container|ContainerDb|ContainerQueue|Component|ComponentDb|ComponentQueue)(_Ext)?\("
)


def strip_code(line):
    return INLINE_CODE.sub("", line)


def split_blocks(lines):
    """本文の行と、Mermaid のブロック（開始行番号, 行の一覧）を分ける。"""
    prose = []
    mermaid = []
    fence = None
    lang = ""
    block = []
    start = 0
    for no, line in enumerate(lines, 1):
        m = FENCE.match(line)
        if fence is None:
            if m:
                fence, lang, block, start = m.group(1), m.group(2), [], no
            else:
                prose.append((no, line))
        elif line.strip().startswith(fence[0] * len(fence)) and not line.strip()[len(fence) :].strip():
            if lang == "mermaid":
                mermaid.append((start, block))
            fence = None
        else:
            block.append((no, line))
    return prose, mermaid


def diagram_type(block):
    in_front = False
    for no, line in block:
        s = line.strip()
        if s == "---":
            in_front = not in_front
            continue
        if in_front or not s or s.startswith("%%"):
            continue
        return no, s.split()[0]
    return None, None


def flow_line(line):
    """flowchart の1行から、四角の名前の一覧と、ラベルの無い矢印の数を返す。"""
    s = QUOTED.sub("", line)
    s = CLASS_SUFFIX.sub("", s)
    s = TEXT_ON_ARROW.sub(lambda m: f"-->|{m.group(2)}|", s)
    for _ in range(3):
        for shape in SHAPES:
            s = shape.sub("", s)
    unlabeled = 0
    parts = []
    pos = 0
    for m in ARROW.finditer(s):
        parts.append(s[pos : m.start()])
        rest = s[m.end() :]
        label = EDGE_LABEL.match(rest)
        if label:
            pos = m.end() + label.end()
        else:
            unlabeled += 1
            pos = m.end()
    parts.append(s[pos:])
    ids = []
    for part in parts:
        for piece in part.split("&"):
            ids += NODE_ID.findall(piece)
    return ids, unlabeled


def check_mermaid(path, start, block, platform):
    problems = []
    no, kind = diagram_type(block)
    if kind is None:
        return problems
    if platform == "ado" and kind not in ADO_DIAGRAMS:
        hint = ADO_REPLACEMENT.get(kind, "platforms.md の「表示できる図の種類」で描き替える")
        problems.append(f"{path}:{no}: ADO Wiki は {kind} を表示できない。{hint}")
    if kind in ("graph", "flowchart"):
        boxes = []
        for lno, line in block:
            if lno == no or FLOW_SKIP.match(line) or not line.strip():
                continue
            if platform == "ado" and re.search(r"-{4,}>", line):
                problems.append(f"{path}:{lno}: ADO Wiki は長い矢印（---->）を表示できない")
            if platform == "ado" and re.search(r"<[a-zA-Z/][^>]*>|fa:fa-", line):
                problems.append(f"{path}:{lno}: ADO Wiki の図に HTML タグや Font Awesome を使わない")
            ids, unlabeled = flow_line(line)
            boxes += [i for i in ids if i not in boxes]
            if unlabeled:
                problems.append(f"{path}:{lno}: ラベルの無い矢印がある。矢印に渡すもの（呼び出し・データ名など）を書く")
        boxes = list(dict.fromkeys(boxes))
        if len(boxes) > MAX_BOXES:
            problems.append(
                f"{path}:{start}: 四角が {len(boxes)} つある（1枚に {MAX_BOXES} つまで）。範囲を分けるか連作にする"
            )
    elif kind.startswith("C4"):
        count = sum(1 for _, line in block if C4_ELEMENT.match(line))
        if count > MAX_BOXES:
            problems.append(f"{path}:{start}: 四角が {count} つある（1枚に {MAX_BOXES} つまで）。範囲を分けるか連作にする")
    return problems


def check_headings(path, prose):
    problems = []
    h1 = 0
    prev = 0
    for no, line in prose:
        m = HEADING.match(line)
        if not m:
            continue
        level = len(m.group(1))
        if level == 1:
            h1 += 1
            if h1 == 2:
                problems.append(f"{path}:{no}: h1 が2つ以上ある。h1 は文書の題の1つだけにする")
        if prev and level > prev + 1:
            problems.append(f"{path}:{no}: 見出しの段を飛ばしている（h{prev} の次が h{level}）")
        prev = level
    return problems


def check_style(path, prose):
    problems = []
    for no, line in prose:
        m = POLITE.search(strip_code(line))
        if m:
            problems.append(f"{path}:{no}: 「{m.group(0)}」がある。本文はである調で書く")
    return problems


def check_ado_page(path):
    problems = []
    stem = path.stem
    if " " in path.name:
        problems.append(f"{path}: ファイル名に空白がある。ADO Wiki では空白を - にする")
    if re.search(r"[\\#]", path.name) or stem.startswith(".") or stem.endswith("."):
        problems.append(f"{path}: ADO Wiki のページ名に使えないファイル名である（\\・# を含むか、. で始まるか終わる）")
    order = path.parent / ".order"
    if order.exists():
        pages = [p.strip() for p in order.read_text(encoding="utf-8").splitlines()]
        if stem not in pages:
            problems.append(f"{path}: 同じフォルダの .order に {stem} が無い")
    return problems


def check(path, platform):
    lines = path.read_text(encoding="utf-8").splitlines()
    problems = []
    for no, line in enumerate(lines, 1):
        if line.strip().startswith("::: mermaid"):
            problems.append(f"{path}:{no}: ::: mermaid を使わず ```mermaid のコードブロックで書く")
    prose, mermaid = split_blocks(lines)
    for start, block in mermaid:
        problems += check_mermaid(path, start, block, platform)
    problems += check_headings(path, prose)
    problems += check_style(path, prose)
    if platform == "ado":
        problems += check_ado_page(path)
    return problems


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--platform", choices=["ado", "github"], required=True)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    problems = []
    for path in args.files:
        if not path.is_file():
            print(f"{path}: ファイルが無い", file=sys.stderr)
            return 2
        problems += check(path, args.platform)
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

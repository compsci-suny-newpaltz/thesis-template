#!/usr/bin/env python3
"""Write the files of the IEEE version that are made from other files.

    python3 tools/make_ieee.py            write them
    python3 tools/make_ieee.py --check    only say whether they are up to date

The folder ieee/ holds a paper in the format of the IEEE journals. Three
of its files are not written by hand:

    ieee/paper-access.tex     the paper for IEEE Access, in IEEE's
                              class ieeeaccess
    ieee/paper-journal.tex    the same paper for the other IEEE
                              journals, in the class IEEEtran
    ieee/figures/figure-setup.tex
                              what every figure file of the paper
                              starts with

The two papers come from one text, tools/ieee-paper.tex, so that they
cannot drift apart. In that file a line "%% for access:" starts lines
that only paper-access.tex gets, "%% for journal:" lines that only
paper-journal.tex gets, and "%% for both:" ends either.

figure-setup.tex is tools/ieee-figure-setup.tex with two parts of
thesis-setup.tex put in: the packages for drawing, and the colors and
the styles of diagrams and charts. A picture therefore looks the same in
a thesis and in a paper.

Run the script after a change to tools/ieee-paper.tex,
tools/ieee-figure-setup.tex or thesis-setup.tex. The automated build of
the template repository fails when one of the three files is not what
this script writes. Needs Python 3.9 or later and nothing else.
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = "tools/ieee-paper.tex"
FIGURE_SETUP = "tools/ieee-figure-setup.tex"
MARKER = re.compile(r"^%% for (access|journal|both):[ \t]*$")

# What each paper must hold, and what it must not: a slip in the markers
# of tools/ieee-paper.tex shows here and not in a failed build at IEEE.
MUST_HOLD = {
    "access": ["\\documentclass{ieeeaccess}", "\\history{", "\\doi{", "\\address[1]{",
               "\\tfootnote{", "\\corresp{", "\\begin{keywords}", "\\end{keywords}", "\\titlepgskip", "\\EOD"],
    "journal": ["\\documentclass[journal]{IEEEtran}", "\\thanks{", "\\markboth{",
                "\\begin{IEEEkeywords}", "\\end{IEEEkeywords}"],
}
MUST_NOT_HOLD = {
    "access": ["\\documentclass[journal]", "\\thanks{", "{IEEEkeywords}"],
    "journal": ["ieeeaccess", "\\history{", "\\doi{", "\\address[", "\\tfootnote{", "\\corresp{",
                "\\titlepgskip", "\\EOD", "\\headeretal", "{keywords}"],
}


class Problem(Exception):
    pass


def read(name: str) -> str:
    """The text of a file of the template."""
    path = ROOT / name
    if not path.is_file():
        raise Problem(f"{name} is missing")
    text = path.read_text(encoding="utf-8")
    return text if text.endswith("\n") else text + "\n"


def between(text: str, name: str, start: str, end: str) -> str:
    """The lines of text from the line that starts with `start` up to, and
    without, the line that starts with `end`."""
    lines = text.splitlines(keepends=True)
    first = [i for i, line in enumerate(lines) if line.startswith(start)]
    if len(first) != 1:
        raise Problem(f"{name}: expected one line that starts with {start!r} and found {len(first)}")
    last = [i for i, line in enumerate(lines) if line.startswith(end) and i > first[0]]
    if not last:
        raise Problem(f"{name}: no line after it starts with {end!r}")
    return "".join(lines[first[0]:last[0]])


def without_comments(text: str) -> str:
    """Drop the lines that hold only a comment, except the headings of the
    parts ("% --- Page layout ---"). A line of code keeps its own comment.
    Dropping a whole comment line changes nothing in what LaTeX reads."""
    kept = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("%") and not re.match(r"% --- .* -+$", stripped):
            continue
        if not stripped and kept and not kept[-1].strip():
            continue                      # one empty line at most
        kept.append(line.rstrip())
    while kept and not kept[0].strip():
        kept.pop(0)
    return "\n".join(kept).rstrip("\n") + "\n"


def paper(which: str) -> str:
    """The text of tools/ieee-paper.tex for one of the two classes."""
    kept = []
    state = "both"
    for number, line in enumerate(read(PAPER).splitlines(), 1):
        marker = MARKER.match(line)
        if marker:
            state = marker.group(1)
            continue
        if line.startswith("%%"):
            raise Problem(f"{PAPER}, line {number}: a line that starts with %% must be one of "
                          f'"%% for access:", "%% for journal:" and "%% for both:": {line!r}')
        if state not in ("both", which):
            continue
        if line != line.rstrip():
            raise Problem(f"{PAPER}, line {number} ends with a space")
        if not line and kept and not kept[-1]:
            continue                      # one empty line at most
        kept.append(line)
    if state != "both":
        raise Problem(f'{PAPER} ends inside a part "%% for {state}:": close it with "%% for both:"')
    text = "\n".join(kept).rstrip("\n") + "\n"
    code = "\n".join(line.split("%", 1)[0] if not line.replace("\\%", "").lstrip().startswith("%")
                     else "" for line in text.splitlines())
    for needed in MUST_HOLD[which]:
        if needed not in code:
            raise Problem(f"the paper for {which} would lack {needed}")
    for wrong in MUST_NOT_HOLD[which]:
        if wrong in code:
            raise Problem(f"the paper for {which} would hold {wrong}, which belongs to the other class")
    if not text.rstrip().endswith("\\end{document}"):
        raise Problem(f"the paper for {which} would not end with \\end{{document}}")
    return text


def figure_setup() -> str:
    """tools/ieee-figure-setup.tex with the parts of thesis-setup.tex put in."""
    setup = read("thesis-setup.tex")
    shared = {
        "packages": between(setup, "thesis-setup.tex", "\\usepackage{tikz}", "\\usepackage{algpseudocode}"),
        "styles": without_comments(between(setup, "thesis-setup.tex", "% --- Colors of diagrams and charts",
                                           "% --- Alt text for math")),
    }
    out = []
    used = set()
    for line in read(FIGURE_SETUP).splitlines(keepends=True):
        if line.startswith("%% shared: "):
            name = line[len("%% shared: "):].strip()
            if name not in shared or name in used:
                raise Problem(f"{FIGURE_SETUP}: unknown or repeated line {line.strip()!r}")
            used.add(name)
            out.append(shared[name].rstrip("\n") + "\n")
        else:
            out.append(line)
    if used != set(shared):
        raise Problem(f"{FIGURE_SETUP}: no line '%% shared: {sorted(set(shared) - used)[0]}'")
    text = "".join(out)
    for needed in ("\\usepackage{pgfplots}", "\\definecolor{dInk}", "thesis chart/.style", "series a/.style",
                   "bars a/.style", "\\thesisusecolors{\\thesiscolors}"):
        if needed not in text:
            raise Problem(f"figure-setup.tex would lack {needed}: thesis-setup.tex has changed, "
                          "bring tools/make_ieee.py in line with it")
    return text


def build() -> dict[str, str]:
    return {
        "ieee/figures/figure-setup.tex": figure_setup(),
        "ieee/paper-journal.tex": paper("journal"),
        "ieee/paper-access.tex": paper("access"),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true",
                        help="write nothing; exit with 1 when a file differs from what this script writes")
    args = parser.parse_args(argv)
    try:
        files = build()
    except Problem as problem:
        print(f"make_ieee: {problem}", file=sys.stderr)
        return 2
    stale = 0
    for name, text in files.items():
        target = ROOT / name
        old = target.read_text(encoding="utf-8") if target.is_file() else None
        lines = text.count("\n")
        if old == text:
            print(f"{name} is up to date ({lines} lines)")
            continue
        if not args.check:
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            print(f"wrote {name} ({lines} lines)")
            continue
        stale += 1
        if old is None:
            print(f"{name} is missing. Run: python3 tools/make_ieee.py")
            continue
        diff = list(difflib.unified_diff(old.splitlines(), text.splitlines(), "in the repository",
                                         "from the files of the template", lineterm="", n=1))
        print(f"{name} is not what the files of the template give. Run: python3 tools/make_ieee.py")
        print("\n".join(diff[:60]))
        if len(diff) > 60:
            print(f"... and {len(diff) - 60} more lines")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())

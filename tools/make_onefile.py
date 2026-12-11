#!/usr/bin/env python3
"""Write thesis-onefile.tex, the template as one file.

    python3 tools/make_onefile.py            write thesis-onefile.tex
    python3 tools/make_onefile.py --check    only say whether it is up to date

thesis-onefile.tex is a short thesis that needs no other file: a student
can copy it alone into an empty folder and build it. It is not written by
hand. This script puts it together from the files of the full template, so
that both build the same pages in the same format:

    thesis.tex               the details, the choices and the lines before them
    thesis-setup.tex         the format, without its comments
    thesis-macros.tex        the commands of the author
    chapters/00-front.tex    the title page, the approval page, the front matter
    tools/onefile-body.tex   the text of the short thesis; each \\input line
                             in it is replaced by the example file it names
    refs.bib                 the sample sources

Run it after a change to one of these files. The automated build of the
template repository fails when thesis-onefile.tex is not what this script
writes. Needs Python 3.9 or later and nothing else.
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = "thesis-onefile.tex"
BODY = "tools/onefile-body.tex"
RULE = "% " + "=" * 69

HEADER = f"""\
% !TEX program = lualatex
{RULE}
%  Master's thesis template in one file, State University of New York
%  at New Paltz.
%
%  This file is the whole template. Copy it into an empty folder and
%  build it. Fill in the block "Thesis details" below, pass over the
%  block "THE FORMAT", and write your text after the line "YOUR THESIS
%  STARTS HERE".
%
%  Compile with LuaLaTeX, LaTeX 2025-11-01 or later (TeX Live 2026, or
%  TeX Live 2025 with all of its updates). In a terminal in the folder
%  of this file:
%      latexmk -lualatex {OUTPUT}
%  On Overleaf, in the project settings: compiler LuaLaTeX, TeX Live 2026.
%
%  The PDF follows the Library's format rules (one-inch margins, Times New
%  Roman, Calibri or Arial at 12 points, double spacing, every page
%  numbered, title page and committee approval page first) and is tagged
%  for accessibility (PDF/UA-2): it has a title, a language, headings,
%  alt text for every figure and formula, and tables with header cells.
%
%  Fix every LaTeX error before you trust the PDF. A build that stops on
%  an error can leave the accessibility tags incomplete.
%
%  The full template has a file for each chapter, many more examples of
%  figures, tables, proofs and listings, an install guide for macOS,
%  Windows and Linux (INSTALL.md), and a script that checks the finished
%  PDF against the Library's requirements:
%      https://github.com/compsci-suny-newpaltz/thesis-template
%  The university logo is printed on the title page when its file from
%  that repository lies beside this file as figures/newpaltz-logo.png.
%
%  This file is written by tools/make_onefile.py of that repository.
%  Change your own copy freely. In the repository, change the files it
%  is made from and run the script again.
{RULE}
"""

FORMAT_BANNER = f"""\
{RULE}
%  THE FORMAT: page layout, fonts, headings, colors and environments.
%
%  There is normally nothing to change from here to the line "YOUR OWN
%  COMMANDS". The same lines, with a comment on every part, are the file
%  thesis-setup.tex of the full template.
{RULE}
"""

MACROS_BANNER = f"""\
{RULE}
%  YOUR OWN COMMANDS. The lines below are examples: keep what helps,
%  delete the rest, and add your own. A command defined here once is
%  typed the same way everywhere.
{RULE}
"""

FRONT_BANNER = f"""\
{RULE}
%  FRONT MATTER (roman page numbers)
%  Title page, committee approval page, abstract, acknowledgments,
%  contents, lists of figures and tables.
%
%  The title page and the committee approval page follow the Library's
%  sample (Committee_Approval.pdf, linked from the Library's guidelines)
%  and the form of theses accepted in the Department of Computer Science:
%  the same lines in the same order, centered, with the title in capitals.
%  Their text comes from the block "Thesis details", so there is normally
%  nothing to edit on these two pages.
%
%  Both pages are counted (i and ii) and, as in the Library's sample,
%  carry no printed number. Every later page prints its number. Set
%  \\thesisfrontnumbers to yes to print i and ii as well.
{RULE}
"""

TERMS_HINT = """\
% --- Terms and symbols (optional) -----------------------------------------
% A list of terms and abbreviations, or of symbols, goes here, as a table
% with one row for each:
%   \\frontchapter{TERMS AND ABBREVIATIONS}
%   \\begin{tightblock}
%   \\begin{longtable}{L{3.3cm}L{11.2cm}}
%     \\toprule
%     Term & Meaning \\\\
%     \\midrule
%     \\endhead
%     Baseline & The existing method against which a new method is compared. \\\\
%     \\bottomrule
%   \\end{longtable}
%   \\end{tightblock}
"""

# Words that are right in the full template and wrong in a single file.
# Each entry: file, text in that file, text in thesis-onefile.tex, and how
# often the text occurs in the file. The script stops when a count is off,
# so a change to one of the files cannot slip past this list.
REPLACEMENTS = [
    ("thesis.tex", 'Build it with "latexmk", or', 'Build it with "latexmk -lualatex", or', 1),
    ("thesis.tex", "(see INSTALL.md)", "(see the top of this file)", 2),
    ("thesis-macros.tex",
     "% Vectors and matrices in bold, norms, and the other notation of the\n"
     "% examples on linear algebra, optimization and machine learning. The\n"
     "% files in examples/ use these commands: keep them while you keep those.\n",
     "% Vectors and matrices in bold, norms, and other notation of linear\n"
     "% algebra, optimization and machine learning.\n", 1),
    ("chapters/00-front.tex", "lines of \\thesiscommittee in thesis.tex.", "lines of \\thesiscommittee at the top of this file.", 1),
    ("chapters/00-front.tex", "is set to yes in\n% thesis.tex.", "is set to yes at\n% the top of this file.", 1),
    ("chapters/00-dedication.tex", "yes in thesis.tex.", "yes at the top of this file.", 1),
    ("examples/figures/line-chart.tex", "series d from thesis-setup.tex differ",
     "series d of the format differ", 1),
    ("examples/figures/pending-figure.tex", "% tools/notes.py lists every placeholder with its page.\n", "", 1),
    ("examples/other/equations.tex", "and add it to the list of symbols in the front matter.",
     "and add it to the list of symbols if the thesis has one.", 1),
    ("refs.bib", "%  refs.bib: the bibliography.\n", "%  The bibliography.\n", 1),
]


class Problem(Exception):
    pass


def read(name: str) -> str:
    """The text of a file of the template, with the replacements for it."""
    path = ROOT / name
    if not path.is_file():
        raise Problem(f"{name} is missing")
    text = path.read_text(encoding="utf-8")
    for file, old, new, count in REPLACEMENTS:
        if file != name:
            continue
        found = text.count(old)
        if found != count:
            raise Problem(f"{name}: expected {count} time(s) and found {found} time(s): {old!r}. "
                          "Bring the list REPLACEMENTS in tools/make_onefile.py in line with the file")
        text = text.replace(old, new)
    if not text.endswith("\n"):
        text += "\n"
    return text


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


def without_header(text: str, name: str) -> str:
    """Drop the comment block at the top of a file, which ends with a rule."""
    lines = text.splitlines(keepends=True)
    rules = [i for i, line in enumerate(lines) if line.startswith("% ====")]
    if len(rules) < 2 or rules[0] != 0:
        raise Problem(f"{name}: the comment block at its top is not framed by two rules")
    rest = lines[rules[1] + 1:]
    while rest and not rest[0].strip():
        rest.pop(0)
    return "".join(rest)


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


INPUT_LINE = re.compile(r"^[ \t]*\\input\{([^}]+)\}[ \t]*$")
INSERT_LINE = re.compile(r"^%% insert: (\S+)[ \t]*$")


def expand(text: str, name: str, depth: int = 0) -> str:
    """Replace each line that holds only \\input{file} by that file."""
    if depth > 5:
        raise Problem(f"{name}: \\input lines nested more than five deep")
    out = []
    for line in text.splitlines(keepends=True):
        found = INPUT_LINE.match(line.rstrip("\n"))
        insert = INSERT_LINE.match(line.rstrip("\n"))
        if found:
            target = found.group(1)
            if not target.endswith(".tex"):
                target += ".tex"
            out.append(expand(read(target), target, depth + 1))
        elif insert:
            out.append(read(insert.group(1)))
        else:
            out.append(line)
    return "".join(out)


def build() -> str:
    thesis = read("thesis.tex")
    top = between(thesis, "thesis.tex", "% Stops the build with one plain message", "\\input{thesis-setup}")
    setup = without_comments(without_header(read("thesis-setup.tex"), "thesis-setup.tex"))
    macros = without_header(read("thesis-macros.tex"), "thesis-macros.tex")

    front = read("chapters/00-front.tex")
    front_lines = front.splitlines(keepends=True)
    rules = [i for i, line in enumerate(front_lines) if line.startswith("% ====")]
    if len(rules) < 2 or rules[0] != 0:
        raise Problem("chapters/00-front.tex: the comment block at its top is not framed by two rules")
    # FRONT_BANNER stands for the comment block at the top of the file
    front_body = "".join(front_lines[rules[1] + 1:])
    marker = "% --- Terms and symbols (optional)"
    if front_body.count(marker) != 1:
        raise Problem(f"chapters/00-front.tex: expected one line that starts with {marker!r}")
    front_body = front_body[:front_body.index(marker)]
    front_body = expand(front_body, "chapters/00-front.tex")

    body = expand(read(BODY), BODY)

    parts = [
        HEADER, "\n",
        top.rstrip("\n"), "\n\n",
        FORMAT_BANNER, setup, "\n",
        MACROS_BANNER, macros.rstrip("\n"), "\n\n",
        "\\begin{document}\n\n",
        FRONT_BANNER, front_body.rstrip("\n"), "\n\n",
        TERMS_HINT, "\n",
        body.rstrip("\n"), "\n\n",
        "\\end{document}\n",
    ]
    text = "".join(parts)

    # What a single file must not hold.
    problems = []
    for number, line in enumerate(text.splitlines(), 1):
        code = line.split("%", 1)[0] if not line.lstrip().startswith("%") else ""
        if "\\input{" in code or "\\include{" in code:
            problems.append(f"line {number} still reads another file: {line.strip()}")
        for found in re.findall(r"\{((?:data|figures|chapters|examples)/[^}]*)\}", code):
            if found != "figures/newpaltz-logo.png":
                problems.append(f"line {number} needs the file {found}")
        if line != line.rstrip():
            problems.append(f"line {number} ends with a space")
    if problems:
        raise Problem("the single file would not stand alone:\n  " + "\n  ".join(problems[:12]))
    return text


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true",
                        help=f"write nothing; exit with 1 when {OUTPUT} differs from what this script writes")
    args = parser.parse_args(argv)
    try:
        text = build()
    except Problem as problem:
        print(f"make_onefile: {problem}", file=sys.stderr)
        return 2
    target = ROOT / OUTPUT
    old = target.read_text(encoding="utf-8") if target.is_file() else None
    lines = text.count("\n")
    if args.check:
        if old == text:
            print(f"{OUTPUT} is up to date ({lines} lines)")
            return 0
        if old is None:
            print(f"{OUTPUT} is missing. Run: python3 tools/make_onefile.py")
            return 1
        diff = list(difflib.unified_diff(old.splitlines(), text.splitlines(), "in the repository",
                                         "from the files of the template", lineterm="", n=1))
        print(f"{OUTPUT} is not what the files of the template give. Run: python3 tools/make_onefile.py")
        print("\n".join(diff[:60]))
        if len(diff) > 60:
            print(f"... and {len(diff) - 60} more lines")
        return 1
    if old == text:
        print(f"{OUTPUT} is up to date ({lines} lines)")
        return 0
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(f"wrote {OUTPUT} ({lines} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

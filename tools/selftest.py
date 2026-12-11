#!/usr/bin/env python3
"""Prove that tools/check_thesis.py catches faults.

    python3 tools/selftest.py [--keep] [--jobs N]

A checker that passes everything proves nothing. This script builds the
template once and confirms that the checker passes it. Then it makes
copies with one fault each (narrow margins, 11 pt type, a picture without
alt text, a table without header cells, and so on) and confirms that the
checker fails every copy for the right reason.

It needs latexmk and LuaLaTeX on the PATH and the packages of
tools/requirements.txt, and it takes a few minutes. It is for people who
change the template or the checker, not for writing a thesis.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LATEXMK = ["latexmk", "-lualatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error", "thesis.tex"]


def replace(path, old, new, regex=False):
    def edit(folder):
        f = folder / path
        s = f.read_text(encoding="utf-8")
        t = re.sub(old, lambda m: new, s, count=1, flags=re.S) if regex else s.replace(old, new, 1)
        if s == t:
            raise RuntimeError(f"{path}: the text to change was not found: {old[:60]!r}")
        f.write_text(t, encoding="utf-8")
    return edit


def append(path, text):
    def edit(folder):
        f = folder / path
        f.write_text(f.read_text(encoding="utf-8") + "\n" + text + "\n", encoding="utf-8")
    return edit


# name, what is broken, the edit of the source, the FAIL line that has to appear
SOURCE_CASES = [
    ("margins", "margins of 0.9 inch",
     replace("thesis-setup.tex", "margin=1in, bottom=1.083in", "margin=0.9in"),
     r"Ink reaches into the 1-inch margin"),
    ("type-size", "11 pt type",
     replace("thesis.tex", r"\documentclass[12pt,", r"\documentclass[11pt,"),
     r"The text is 1[01](\.\d+)? pt, not 12 pt"),
    ("spacing", "one-and-a-half line spacing",
     replace("thesis-setup.tex", r"\doublespacing", r"\onehalfspacing"),
     r"Not double-spaced"),
    ("typeface", "a typeface the Library does not name",
     replace("thesis.tex", r"\input{thesis-setup}", "\\input{thesis-setup}\n\\setmainfont{Latin Modern Roman}"),
     r"which is not Times New Roman, Calibri or Arial"),
    ("diagram-alt", "a diagram without alt text",
     replace("examples/figures/tree-diagram.tex", r"\s*alt=\{.*?\},(?=\s*key/\.style)", "", regex=True),
     r"caption\(s\) stand beside a picture that is not in the tags"),
    ("image-alt", "an image without alt text",
     replace("examples/figures/image-from-file.tex", r",\s*alt=\{.*?\}\]", "]", regex=True),
     r"alt text\(s\) are a file name|without alt text"),
    ("page-numbers", "pages without a number",
     replace("thesis-setup.tex", r"\pagestyle{plain}", r"\pagestyle{empty}"),
     r"carry no printed page number"),
    ("page-sequence", "a jump in the page numbers",
     replace("chapters/c03-problem.tex", r"\chapter{Problem Statement}", "\\chapter{Problem Statement}\n\\setcounter{page}{50}"),
     r"page numbers are not in sequence"),
    ("table-header", "a table without header cells",
     replace("examples/tables/basic-table.tex", r"\begin{table}[htbp]", "\\tagpdfsetup{table/header-rows={}}\n\\begin{table}[htbp]"),
     r"tables have no header cells"),
    ("typed-list", "a list typed by hand",
     append("chapters/c01-introduction.tex",
            "\\par\\noindent\\textbullet\\ A first item typed by hand.\\par\\noindent\\textbullet\\ A second one.\\par"),
     r"bullet that is typed by hand"),
    ("contrast", "light gray text",
     append("chapters/c01-introduction.tex", "\\par{\\color{dGray!45}This sentence is too light to read with ease.}\\par"),
     r"too little contrast"),
    ("heading-skip", "a heading level that is skipped",
     replace("chapters/c01-introduction.tex", r"\section{Motivation}", r"\subsection{Motivation}"),
     r"a level is skipped"),
    ("title-page", "a title page with other wording",
     replace("chapters/00-front.tex", "In Partial Fulfillment of the Requirements for the Degree of", "A thesis for the degree of"),
     r"Page 1 does not read like the Library's sample title page"),
    ("wide-content", "a rule wider than the text",
     append("chapters/c01-introduction.tex", "\\par\\noindent\\rule{7.2in}{2pt}\\par"),
     r"Ink reaches into the 1-inch margin|wider than the text"),
    ("reference", "a reference to a label that does not exist",
     append("chapters/c01-introduction.tex", "See \\cref{fig:does-not-exist}."),
     r"Unresolved references|Undefined reference"),
]


def rename_heading_key(folder):
    f = folder / "thesis-setup.tex"
    s = f.read_text(encoding="utf-8")
    t = s.replace("after-vspace         = 30pt,", "after-vspace-renamed = 30pt,")
    if s == t:
        raise RuntimeError("thesis-setup.tex: the heading setting to rename was not found")
    f.write_text(t, encoding="utf-8")


# Only for a LaTeX release that sets headings with templates (2026-06-01 and later).
HEADING_CASE = ("heading-key", "a heading setting that LaTeX does not know", rename_heading_key,
                r"heading settings of thesis-setup.tex do not fit this LaTeX release")


def strip_tags(pdf):
    for key in ("/StructTreeRoot", "/MarkInfo"):
        if key in pdf.Root:
            del pdf.Root[key]


def strip_language(pdf):
    del pdf.Root["/Lang"]


def strip_title(pdf):
    if "/Title" in pdf.docinfo:
        del pdf.docinfo["/Title"]
    with pdf.open_metadata(set_pikepdf_as_editor=False, update_docinfo=False) as meta:
        if "dc:title" in meta:
            del meta["dc:title"]


PDF_CASES = [
    ("untagged", "a PDF without tags", strip_tags, r"the PDF is not tagged"),
    ("language", "a PDF without a language", strip_language, r"does not state its language"),
    ("title", "a PDF without a title", strip_title, r"no document title"),
]


def font_names_case():
    """The names under which the three typefaces and their stand-ins appear in a PDF."""
    sys.path.insert(0, str(ROOT / "tools"))
    import check_thesis
    table = [("TimesNewRomanPSMT", "Times New Roman", True), ("ABCDEF+TimesNewRomanPS-BoldItalicMT", "Times New Roman", True),
             ("ArialMT", "Arial", True), ("Arial-BoldMT", "Arial", True),
             ("Calibri", "Calibri", True), ("Calibri-Italic", "Calibri", True),
             ("TeXGyreTermes-Regular", "Times New Roman", False), ("Arimo-Bold", "Arial", False),
             ("Carlito-Regular", "Calibri", False), ("LMRoman12-Regular", None, False)]
    wrong = [name for name, family, exact in table
             if check_thesis.font_family(name) != (family, exact) or (exact and check_thesis.font_display(name) != family)]
    return ("font-names", "the names of the typefaces and their stand-ins", not wrong,
            "are recognized" if not wrong else "not recognized: " + ", ".join(wrong))


def log_errors_case():
    """Which lines of a log count as errors, in the forms that three releases of TeX Live write."""
    sys.path.insert(0, str(ROOT / "tools"))
    import check_thesis
    stop = "Infinite glue shrinkage found in box being split."
    here = "./examples/tables/long-table.tex:76: "
    table = [
        # the log, the number of errors, the number of reports that LaTeX steps over
        ("! " + stop + "\n", 0, 1),
        ((here + stop)[:79] + "\n" + (here + stop)[79:] + "\n", 0, 1),
        ((here + "ignored: " + stop)[:80] + "\n" + (here + "ignored: " + stop)[80:] + "\n", 0, 1),
        (here + "ignored: " + stop + "\n", 0, 1),
        ("! Undefined control sequence.\n" + here + "ignored: " + stop + "\n", 1, 1),
        ("./chapters/01-introduction.tex:12: Undefined control sequence.\n", 1, 0),
        ("! Infinite glue shrinkage found in a paragraph.\n", 1, 0),
        ("./thesis.tex:80: warning: something\nLaTeX Warning: Label(s) may have changed.\n", 0, 0),
    ]
    wrong = []
    for number, (log, errors, stepped_over) in enumerate(table, 1):
        found = check_thesis.log_errors(check_thesis.joined(log))
        if (len(found[0]), len(found[1])) != (errors, stepped_over):
            wrong.append(f"log {number}: {len(found[0])} errors and {len(found[1])} stepped over")
    return ("log-errors", "the error lines of a build log", not wrong,
            "are told apart from the reports that LaTeX steps over" if not wrong else "; ".join(wrong))


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")


def check(pdf, *options):
    r = run([sys.executable, str(ROOT / "tools" / "check_thesis.py"), str(pdf), *options], ROOT)
    fails = [line.strip() for line in r.stdout.splitlines() if line.strip().startswith("FAIL")]
    return r.returncode, fails, r.stdout


def judge(code, fails, expected):
    hit = [f for f in fails if re.search(expected, f)]
    if code == 1 and hit:
        return True, hit[0]
    return False, (fails[0] if fails else "the checker passed the broken copy")


def source_case(base, work, case):
    name, what, edit, expected = case
    folder = work / name
    shutil.copytree(base, folder)
    try:
        edit(folder)
    except RuntimeError as error:
        return name, what, False, str(error)
    build = run(LATEXMK, folder)
    pdf = folder / "thesis.pdf"
    if not pdf.is_file() or build.returncode not in (0, 12):
        tail = " | ".join(build.stdout.strip().splitlines()[-3:])
        return name, what, False, f"the broken copy did not build (latexmk exit {build.returncode}): {tail[:200]}"
    ok, line = judge(*check(pdf)[:2], expected)
    return name, what, ok, line


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--keep", action="store_true", help="keep the folder with the builds and print its path")
    parser.add_argument("--jobs", type=int, default=4, help="builds to run at the same time (default 4)")
    args = parser.parse_args()
    if not shutil.which("latexmk"):
        sys.exit("latexmk is not on the PATH. Install TeX Live, or run this where the thesis builds.")
    import pikepdf

    work = Path(tempfile.mkdtemp(prefix="thesis-selftest-"))
    base = work / "clean"
    shutil.copytree(ROOT, base, ignore=shutil.ignore_patterns(
        ".git", ".venv", "docs", "__pycache__", "thesis.pdf", "*.aux", "*.log", "*.bbl", "*.blg", "*.fls",
        "*.fdb_latexmk", "*.toc", "*.lof", "*.lot", "*.out", "*.synctex.gz", "*-luamml-mathml.html"))
    print("Building the template as it is ...", flush=True)
    build = run(LATEXMK, base)
    if build.returncode != 0 or not (base / "thesis.pdf").is_file():
        print(build.stdout[-2000:])
        sys.exit("The template itself does not build, so nothing was tested.")
    results = []
    code, fails, _ = check(base / "thesis.pdf")
    results.append(("clean", "the template as it is", code == 0, "passes" if code == 0 else fails[0]))
    code, fails, _ = check(base / "thesis.pdf", "--final")
    ok, line = judge(code, fails, r"placeholder\(s\) in square brackets")
    results.append(("final", "the template with --final", ok, line))
    results.append(font_names_case())
    results.append(log_errors_case())
    for name, what, change, expected in PDF_CASES:
        target = work / f"{name}.pdf"
        with pikepdf.open(base / "thesis.pdf") as pdf:
            change(pdf)
            pdf.save(target)
        ok, line = judge(*check(target, "--no-log")[:2], expected)
        results.append((name, what, ok, line))
    cases = list(SOURCE_CASES)
    if "of type heading" in (base / "thesis.log").read_text(encoding="utf-8", errors="replace"):
        cases.append(HEADING_CASE)
    print(f"Building {len(cases)} broken copies ...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results.extend(pool.map(lambda case: source_case(base, work, case), cases))

    print()
    width = max(len(r[1]) for r in results)
    for name, what, ok, line in results:
        print(f"{'ok    ' if ok else 'MISSED'}  {what:<{width}}  {line[:150]}")
    missed = [r for r in results if not r[2]]
    print()
    print(f"{len(results) - len(missed)} of {len(results)} cases behave as they should."
          + ("" if not missed else " The checker has to be fixed for: " + ", ".join(r[0] for r in missed)))
    if args.keep:
        print(f"Builds kept in {work}")
    else:
        shutil.rmtree(work, ignore_errors=True)
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())

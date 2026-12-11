#!/usr/bin/env python3
"""Prove that tools/check_paper.py catches faults.

    python3 tools/selftest_paper.py [--keep]

A checker that passes everything proves nothing. This script builds the
paper of the folder ieee/ once and confirms that the checker passes it.
Then it makes copies with one fault each (an abstract that is too long, a
caption above its picture, a figure that is printed too small, an image
of low resolution, and so on) and confirms that the checker fails every
copy for the right reason.

It tests paper-journal.tex, and paper-access.tex as well when IEEE's
class ieeeaccess.cls lies in ieee/. It needs latexmk and pdfLaTeX on the
PATH and PyMuPDF, and it takes about a minute. It is for people who
change the paper or the checker, not for writing a paper.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import pymupdf
except ImportError:  # PyMuPDF before 1.24
    try:
        import fitz as pymupdf
    except ImportError:
        sys.exit("PyMuPDF is missing. INSTALL.md shows how to install it.")

ROOT = Path(__file__).resolve().parent.parent
LATEXMK = ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error"]


def replace(old, new):
    """Put new in place of old, which has to stand in the paper."""
    def edit(folder, paper):
        f = folder / paper
        s = f.read_text(encoding="utf-8")
        if old not in s:
            raise RuntimeError(f"{paper}: the text to change was not found: {old[:60]!r}")
        f.write_text(s.replace(old, new, 1), encoding="utf-8")
    return edit


def rewrite(pattern, result):
    """The same with a regular expression, for moving and cutting parts."""
    def edit(folder, paper):
        f = folder / paper
        s = f.read_text(encoding="utf-8")
        changed, count = re.subn(pattern, result, s, count=1, flags=re.S)
        if not count:
            raise RuntimeError(f"{paper}: the text to change was not found: {pattern[:60]!r}")
        f.write_text(changed, encoding="utf-8")
    return edit


def picture(ending, dpi):
    """Put a picture of a figure, drawn as pixels, in place of the line chart."""
    def edit(folder, paper):
        page = pymupdf.open(folder / "figures" / "line-chart.pdf")[0]
        page.get_pixmap(dpi=dpi, alpha=False).save(folder / "figures" / f"pixels{ending}")
        replace("{line-chart}", f"{{pixels{ending}}}")(folder, paper)
    return edit


def picture_inside(dpi):
    """The same picture inside a PDF file, as a program writes it that cannot export lines and type."""
    def edit(folder, paper):
        page = pymupdf.open(folder / "figures" / "line-chart.pdf")[0]
        out = pymupdf.open()
        sheet = out.new_page(width=page.rect.width, height=page.rect.height)
        sheet.insert_image(sheet.rect, pixmap=page.get_pixmap(dpi=dpi, alpha=False))
        out.save(folder / "figures" / "pixels-inside.pdf")
        replace("{line-chart}", "{pixels-inside}")(folder, paper)
    return edit


FONTS = {
    # Helvetica by name only, as many programs write a chart: the font is not in the file.
    "named": ["<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"],
    # A Type 3 font whose letter S is a filled square.
    "type3": ["<< /Type /Font /Subtype /Type3 /Name /F1 /FontBBox [0 0 750 750] /FontMatrix [0.001 0 0 0.001 0 0] "
              "/CharProcs << /square 6 0 R >> /Encoding << /Type /Encoding /Differences [83 /square] >> "
              "/FirstChar 83 /LastChar 83 /Widths [800] /Resources << >> >>",
              "<< /Length 37 >>\nstream\n800 0 0 0 750 750 d1 0 0 750 750 re f\nendstream"],
    "none": [],
}


def handmade(name, width, height, font):
    """Put a PDF file written by hand, a frame with a word in it, in place of the line chart."""
    def edit(folder, paper):
        text = "" if font == "none" else f" BT /F1 9 Tf 24 {height // 2} Td (SSSSSS) Tj ET"
        stream = f"0.5 w 1 1 {width - 2} {height - 2} re S{text}"
        resources = "<< >>" if font == "none" else "<< /Font << /F1 5 0 R >> >>"
        objects = ["<< /Type /Catalog /Pages 2 0 R >>",
                   "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                   f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /Contents 4 0 R /Resources {resources} >>",
                   f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream"] + FONTS[font]
        out, offsets = "%PDF-1.4\n", []
        for number, body in enumerate(objects, 1):
            offsets.append(len(out))
            out += f"{number} 0 obj\n{body}\nendobj\n"
        start = len(out)
        out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n" + "".join(f"{o:010d} 00000 n \n" for o in offsets)
        out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n"
        (folder / "figures" / f"{name}.pdf").write_bytes(out.encode("ascii"))
        replace("{line-chart}", f"{{{name}}}")(folder, paper)
    return edit


MORE_WORDS = " ".join(["This sentence makes the abstract longer than IEEE allows."] * 8)

# name, what is broken, the edit of the source, the FAIL line that has to appear
CASES = [
    ("abstract-long", "an abstract of more than 250 words",
     replace("Replace this\nparagraph with your own", MORE_WORDS + "\nReplace this\nparagraph with your own"),
     r"The abstract has \d+ words, and IEEE asks for"),
    ("abstract-citation", "a citation in the abstract",
     replace("to read on. IEEE asks", "to read on \\cite{sample-book}. IEEE asks"),
     r"The abstract holds a citation"),
    ("abstract-paragraphs", "an abstract of two paragraphs",
     replace("This article is a template:", "\n\nThis article is a template:"),
     r"The abstract has more than one paragraph"),
    ("figure-word", '"Figure" in place of "Fig."',
     replace("Fig.~\\ref{fig:errorbars} draws", "Figure~\\ref{fig:errorbars} draws"),
     r'IEEE writes "Fig\." with a period'),
    ("equation-word", '"Eq." before the number of a formula',
     replace("a\nspeed-up of 1.75 by \\eqref{eq:speedup}.", "a\nspeed-up of 1.75 by Eq.~\\eqref{eq:speedup}."),
     r'IEEE refers to a formula as "\(1\)"'),
    ("caption-above", "a caption above its picture",
     rewrite(r"(  \\includegraphics\[width=\\columnwidth\]\{bar-chart\}\n)(  \\caption\{.*?\}\n  \\label\{fig:errorbars\}\n)", r"\2\1"),
     r"has its caption above the picture"),
    ("title-below", "the title of a table below it",
     rewrite(r"(  \\caption\{[^\n]*\}\n  \\label\{tab:results\}\n)(.*?\\end\{tabular\}\n)", r"\2\1"),
     r"has its title below the table"),
    ("no-label", "a figure without a label",
     replace("  \\label{fig:convergence}\n", ""),
     r"Without a label, so the text cannot refer to it: the figure at line"),
    ("no-reference", "a figure that the text never refers to",
     replace("The\nconfusion matrix of Fig.~\\ref{fig:heatmap} prints", "The\nconfusion matrix prints"),
     r"Never referred to in the text: figure fig:heatmap"),
    ("small-figure", "a page-wide figure printed at the width of a column",
     replace("\\includegraphics[width=\\columnwidth]{line-chart}", "\\includegraphics[width=\\columnwidth]{pipeline}"),
     r"pipeline\.pdf.*percent of its type is of 8 to 10 pt"),
    ("low-resolution", "an image of 72 dots per inch",
     picture(".png", 72), r"pixels\.png: 252 by 141 pixels, 7\d dots per inch at"),
    ("jpeg", "a figure as a JPEG file",
     picture(".jpg", 300), r"pixels\.jpg: IEEE takes JPEG files only for the photographs"),
    ("picture-in-pdf", "a PDF file that only wraps an image of 72 dots per inch",
     picture_inside(72), r"pixels-inside\.pdf.*an image inside it has 7\d dots per inch"),
    ("font-missing", "a figure whose font is not embedded",
     handmade("font-missing", 252, 140, "named"), r"font-missing\.pdf.*font\(s\) not embedded: Helvetica"),
    ("deep-figure", "a figure of 9 inches depth",
     handmade("deep-figure", 252, 648, "none"), r"deep-figure\.pdf.*it is \d\.\d\d in deep at its printed width, more than 8\.5 in"),
    ("reference", "a reference to a label that does not exist",
     replace("Quote a number in the text", "See Fig.~\\ref{fig:none}. Quote a number in the text"),
     r"Undefined reference\(s\): fig:none"),
    ("citation", "a citation of a source that is not in refs.bib",
     replace("a book \\cite{sample-book}", "a book \\cite{no-such-source}"),
     r"Undefined citation\(s\): no-such-source"),
    ("label-twice", "one label on two figures",
     replace("\\label{fig:heatmap}", "\\label{fig:convergence}"),
     r"Label\(s\) defined twice: fig:convergence"),
    ("wide-line", "a rule wider than the column",
     replace("\\subsection{Discussion}", "\\subsection{Discussion}\n\\noindent\\rule{1.1\\columnwidth}{1pt}\n\n"),
     r"wider than their column"),
    ("heading-reference", "a reference inside a heading",
     replace("\\subsection{Discussion}", "\\subsection{Discussion of Fig.~\\ref{fig:lines}}"),
     r"A heading holds"),
    ("page-size", "a page of another size",
     replace("\\usepackage{graphicx}", "\\usepackage{graphicx}\n\\usepackage[paperwidth=7in,paperheight=10in]{geometry}"),
     r"which is not the page of the class"),
]
# For the paper in the class IEEEtran only. The class of IEEE Access sets the line at the top of its pages
# wider than the page by itself, so the checker cannot judge it there.
JOURNAL_CASES = [
    ("long-head", "a name of the journal that is too long for the line at the top of the pages",
     replace("[Name of the Journal],~Vol.", "[Name of the Journal] " + "and More Words " * 12 + ",~Vol."),
     r"The line at the top of the pages is wider"),
]
# A fault that is reported with NOTE: a person has to decide.
NOTE_CASES = [
    ("font-type3", "a figure with a font of Type 3",
     handmade("font-type3", 252, 140, "type3"), r"font-type3\.pdf.*font\(s\) of Type 3"),
]
# For the paper in the class of IEEE Access only.
ACCESS_CASES = [
    ("abstract-short", "an abstract of fewer than 150 words",
     rewrite(r"The examples show figures of the\ntwo widths.*?not measurements\. ", ""),
     r"The abstract has \d+ words, and IEEE asks for 150 to 250"),
    ("terms-order", "index terms that are not in alphabetical order",
     replace("Example article, figure preparation, IEEE format", "Figure preparation, example article, IEEE format"),
     r"The index terms are not in alphabetical order"),
    ("terms-few", "two index terms",
     replace("Example article, figure preparation, IEEE format, LaTeX template.", "Example article, IEEE format."),
     r"2 index terms, and IEEE Access asks for 3 to 10"),
]


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")


def check(pdf, *options):
    """Run the checker: its exit code and its lines by their first word, each with its detail lines."""
    r = run([sys.executable, str(ROOT / "tools" / "check_paper.py"), str(pdf), *options], ROOT)
    if r.returncode not in (0, 1) or "RESULT" not in r.stdout:
        sys.exit(f"tools/check_paper.py itself stopped (exit code {r.returncode}):\n{r.stderr[-1500:]}")
    found = {"FAIL": [], "NOTE": []}
    lines = r.stdout.splitlines()
    for i, line in enumerate(lines):
        status = line.strip()[:4]
        if status in found:
            details = []
            for more in lines[i + 1:]:
                if not more.startswith("          "):
                    break
                details.append(more.strip())
            found[status].append(" | ".join([line.strip()] + details))
    return r.returncode, found


def judge(result, expected, status="FAIL"):
    code, found = result
    hit = [line for line in found[status] if re.search(expected, line)]
    if hit and (code == 1 or status == "NOTE"):
        return True, hit[0]
    if found["FAIL"]:
        return False, "expected another line, got: " + found["FAIL"][0]
    return False, "the checker passed the broken copy"


def broken_copy(base, work, paper, case, status):
    name, what, edit, expected = case
    folder = work / f"{Path(paper).stem}-{name}"
    shutil.copytree(base, folder)
    try:
        edit(folder, paper)
    except RuntimeError as error:
        return name, what, False, str(error)
    build = run(LATEXMK + [paper], folder)
    pdf = (folder / paper).with_suffix(".pdf")
    if not pdf.is_file() or build.returncode not in (0, 12):
        tail = " | ".join(build.stdout.strip().splitlines()[-3:])
        return name, what, False, f"the broken copy did not build (latexmk exit {build.returncode}): {tail[:200]}"
    ok, line = judge(check(pdf), expected, status)
    return name, what, ok, line


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--keep", action="store_true", help="keep the folder with the builds and print its path")
    args = parser.parse_args()
    if not shutil.which("latexmk"):
        sys.exit("latexmk is not on the PATH. Install TeX Live, or run this where the paper builds.")
    work = Path(tempfile.mkdtemp(prefix="paper-selftest-"))
    base = work / "clean"
    shutil.copytree(ROOT / "ieee", base, ignore=shutil.ignore_patterns(
        "paper-*.pdf", "*.aux", "*.log", "*.bbl", "*.blg", "*.fls", "*.fdb_latexmk", "*.out", "*.synctex.gz"))
    papers = ["paper-journal.tex"] + (["paper-access.tex"] if (base / "ieeeaccess.cls").is_file() else [])
    results = []
    for paper in papers:
        access = "access" in paper
        label = "IEEE Access" if access else "IEEE journal"
        print(f"Building {paper} as it is ...", flush=True)
        build = run(LATEXMK + [paper], base)
        pdf = (base / paper).with_suffix(".pdf")
        if build.returncode != 0 or not pdf.is_file():
            print(build.stdout[-2000:])
            sys.exit(f"{paper} itself does not build, so nothing was tested.")
        code, found = check(pdf)
        results.append(("clean", f"{label}: the paper as it is", code == 0, "passes" if code == 0 else found["FAIL"][0]))
        ok, line = judge(check(pdf, "--final"), r"placeholder\(s\) in square brackets")
        results.append(("final", f"{label}: the paper with --final", ok, line))
        alone = work / f"{pdf.stem}-alone"
        alone.mkdir()
        shutil.copy(pdf, alone)
        ok, line = judge(check(alone / pdf.name), r"is not beside the PDF")
        results.append(("alone", f"{label}: the PDF without its .tex file", ok, line))
        cases = [(case, "FAIL") for case in CASES + (ACCESS_CASES if access else JOURNAL_CASES)] + \
                [(case, "NOTE") for case in NOTE_CASES]
        print(f"Building {len(cases)} broken copies of {paper} ...", flush=True)
        for case, status in cases:
            name, what, ok, line = broken_copy(base, work, paper, case, status)
            results.append((name, f"{label}: {what}", ok, line))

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

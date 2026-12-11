#!/usr/bin/env python3
"""Check a paper of the folder ieee/ against what IEEE asks of an article.

    python3 tools/check_paper.py                        every built paper in ieee/
    python3 tools/check_paper.py ieee/paper-access.pdf  one paper
    python3 tools/check_paper.py --final                before sending it to IEEE

The script reads the PDF of the paper, the .tex file and the .log file
beside it, and the files of the figures that the paper includes. It checks
the points that can be measured: the size of the file and of its pages, the
fonts, the length of the abstract, the index terms, the captions and the
references to figures and tables, the width, the depth, the fonts and the
type of every figure, the resolution of every image, and the build log.

The requirements are IEEE's. For IEEE Access:
    https://ieeeaccess.ieee.org/authors/submission-guidelines/
    https://ieeeaccess.ieee.org/authors/preparing-your-article/
and the text of IEEE's template for that journal. For every IEEE journal:
    https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/
A journal can ask for more or for less than these pages do: read its own
information for authors as well. The Library's requirements for a master's
thesis do not apply to a paper, and tools/check_thesis.py is not for it.

Each line of the report starts with one of three words:

    PASS   the paper meets the point
    FAIL   it does not; the script ends with exit code 1
    NOTE   something a person has to look at or decide

--final also fails on placeholders in square brackets that were never
filled in. Needs Python 3.9 or later with PyMuPDF (INSTALL.md).
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

try:
    import pymupdf
except ImportError:  # PyMuPDF before 1.24
    try:
        import fitz as pymupdf
    except ImportError:
        sys.exit("PyMuPDF is missing. INSTALL.md shows how to install it (\"Set up the checker of the finished PDF\"), "
                 "and tools/check_setup.py prints the commands for this computer.")

ROOT = Path(__file__).resolve().parent.parent
INCH = 72.0
COLUMN = 3.5 * INCH          # IEEE: a figure of one column is 3.5 in wide (88.9 mm, 21 picas)
PAGE = 7.16 * INCH           # IEEE: a figure across the page is 7.16 in wide (182 mm, 43 picas)
MM = INCH / 25.4
# What \columnwidth and \textwidth are in the two classes, in points: the width at which the class prints a
# figure that is included at that width. IEEEtran has IEEE's measures. The class of IEEE Access has a
# narrower column, so it prints a file of 3.5 in at 96 percent.
LAYOUT = {"journal": (252.0, 516.0), "access": (85.29 * MM, 177.53 * MM)}
PHOTO = (1.0 * INCH, 1.25 * INCH)   # IEEE: the photograph of an author is 1 in by 1.25 in
MAX_DEPTH = 8.5 * INCH       # template for IEEE Access: a graphic is at most 8.5 in deep
WIDTH_TOLERANCE = 1.0        # points
TYPE_MIN, TYPE_MAX = 8.0, 10.0      # template for IEEE Access: type of about 8 to 10 points; Author Center: about 9 to 10
TYPE_TOLERANCE = 0.3         # points
TYPE_SHARE = 0.70            # share of the characters of a figure that must be of that size; the rest are
                             # indexes and exponents
TYPE_SMALLEST = 6.0          # no type below this, indexes included
PHOTO_DPI, LINE_DPI = 300, 600      # IEEE: color and grayscale images above 300 dpi, line art above 600 dpi
MAX_MB = 40                  # IEEE Access, submission guidelines: no file above 40 MB
ADVISED_PAGES = 20           # IEEE Access: no page limit, authors are advised to stay under 20 pages
ABSTRACT_MAX = 250           # IEEE Author Center: a single paragraph of up to 250 words
ABSTRACT_MIN_ACCESS = 150    # template for IEEE Access: an abstract of 150 to 250 words
TERMS_MIN, TERMS_MAX = 3, 10  # IEEE Access: a minimum of 3 and a maximum of 10 keywords
OVERFULL_PT = 1.0            # a line that sticks out by less than this is not visible in print
VECTOR = {".pdf", ".eps", ".ps", ".mps"}
UNMEASURED = {".eps", ".ps", ".mps"}  # kinds that IEEE takes and that PyMuPDF cannot open
RASTER = {".png", ".tif", ".tiff"}
PHOTO_ONLY = {".jpg", ".jpeg"}      # IEEE takes JPEG files for the photographs of authors only

PLACEHOLDER_RE = re.compile(r"\[[A-Z][A-Za-z']+(?:[\s,][^\[\]]{1,120})?\]")
NOT_PLACEHOLDERS = re.compile(r"^\[(?:Online|Accessed|Software|Computer|Data|Dataset|Preprint|Video|Source)\b", re.I)


class Report:
    def __init__(self):
        self.sections = []
        self.counts = collections.Counter()

    def section(self, title, requirement=None):
        self.sections.append((title, requirement, []))

    def add(self, status, text, details=()):
        self.counts[status] += 1
        self.sections[-1][2].append((status, text, list(details)))

    def passed(self, text, details=()):
        self.add("PASS", text, details)

    def failed(self, text, details=()):
        self.add("FAIL", text, details)

    def note(self, text, details=()):
        self.add("NOTE", text, details)

    def check(self, ok, good, bad, details=()):
        if ok:
            self.passed(good)
        else:
            self.failed(bad, details)

    def print(self, out=sys.stdout):
        for title, requirement, lines in self.sections:
            if not lines:
                continue
            print(file=out)
            print(title.upper(), file=out)
            if requirement:
                print(f"  {requirement}", file=out)
            for status, text, details in lines:
                print(f"  {status}  {text}", file=out)
                for d in details:
                    print(f"          {d}", file=out)


# --------------------------------------------------------------------------
# The source
# --------------------------------------------------------------------------
def without_comments(tex: str) -> str:
    """The source without its comments. The lines stay, so line numbers hold."""
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in tex.splitlines())


def line_of(text: str, position: int) -> int:
    return text.count("\n", 0, position) + 1


def words_of(tex: str) -> list[str]:
    """The words of a piece of LaTeX, as a reader counts them."""
    text = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", tex)     # commands, with an optional argument
    text = re.sub(r"\\.", " ", text)
    text = re.sub(r"[{}~$]", " ", text)
    return [w for w in text.split() if re.search(r"[A-Za-z0-9]", w)]


def environments(code: str, names):
    """Each environment of one of the names: (name, start, body)."""
    pattern = r"\\begin\{(" + "|".join(re.escape(n) for n in names) + r")\}(.*?)\\end\{\1\}"
    return [(m.group(1), m.start(), m.group(2)) for m in re.finditer(pattern, code, re.S)]


def printed_width(option: str, wide: bool, layout):
    """The width at which \\includegraphics[...] prints a file, in points, or None when the option does not say.
    layout is the pair (\\columnwidth, \\textwidth) of the class."""
    m = re.search(r"width\s*=\s*([\d.]*)\s*\\(columnwidth|linewidth|textwidth|hsize)", option)
    if m:
        factor = float(m.group(1)) if m.group(1) else 1.0
        base = layout[1] if m.group(2) == "textwidth" or (wide and m.group(2) != "columnwidth") else layout[0]
        return factor * base
    m = re.search(r"width\s*=\s*([\d.]+)\s*(in|cm|mm|pt|pc)", option)
    if m:
        return float(m.group(1)) * {"in": 72.0, "cm": 72 / 2.54, "mm": 72 / 25.4, "pt": 72 / 72.27, "pc": 12 * 72 / 72.27}[m.group(2)]
    return None


def find_graphic(folder: Path, code: str, name: str):
    """The file that \\includegraphics{name} reads: beside the paper or in a folder of \\graphicspath."""
    folders = [folder]
    path = re.search(r"\\graphicspath\{((?:\{[^{}]*\})+)\}", code)
    if path:
        folders += [folder / p for p in re.findall(r"\{([^{}]*)\}", path.group(1))]
    endings = [""] if Path(name).suffix else [".pdf", ".png", ".jpg", ".jpeg", ".mps", ".eps", ".ps", ".tif", ".tiff"]
    for f in folders:
        for ending in endings:
            candidate = f / (name + ending)
            if candidate.is_file():
                return candidate
    return None


# --------------------------------------------------------------------------
# The checks
# --------------------------------------------------------------------------
def fonts_of(doc):
    """(name, type, embedded) of every font of a PDF. A Type 3 font is drawn by the file itself: it has no
    font program that could be missing."""
    found = {}
    for page in doc:
        for xref, ext, kind, name, *_ in page.get_fonts(full=True):
            found[xref] = (name.split("+")[-1] or "(no name)", kind, ext != "n/a" or kind == "Type3")
    return sorted(set(found.values()))


TYPE3_ADVICE = ("IEEE's PDF specification says to use such fonts only when necessary: their text is often not "
                "found by a search, and a bitmap one prints coarsely. Usual causes: Computer Modern in the T1 "
                "encoding without the package cm-super, or a chart from Matplotlib, which writes Type 3 unless "
                "pdf.fonttype is set to 42")


def check_file(rep, pdf, doc, access):
    rep.section("The file", "IEEE Access: a PDF and its source with the same content, each at most 40 MB; no page "
                "limit, under 20 pages advised." if access else "The limits of size and length are those of the journal.")
    size = pdf.stat().st_size / 1e6
    rep.check(size <= MAX_MB, f"{len(doc)} pages, {size:.1f} MB", f"The PDF has {size:.1f} MB, more than the {MAX_MB} MB "
              "that IEEE Access takes")
    if access and len(doc) > ADVISED_PAGES:
        rep.note(f"{len(doc)} pages: IEEE Access advises to stay under {ADVISED_PAGES} and asks for a reason beyond that")
    sizes = collections.Counter((round(p.rect.width), round(p.rect.height)) for p in doc)
    (w, h), _ = sizes.most_common(1)[0]
    expected = {(576, 783): "8 by 10.875 inches, the page of IEEE Access"} if access else \
        {(612, 792): "US Letter, the page of the class IEEEtran", (595, 842): "A4, the page of IEEEtran with the option a4paper"}
    if len(sizes) > 1:
        rep.failed("The pages have different sizes: " + ", ".join(f"{a} by {b} pt" for a, b in sizes))
    elif (w, h) in expected:
        rep.passed(f"Every page is {expected[(w, h)]}")
    else:
        rep.failed(f"The pages are {w / 72:.2f} by {h / 72:.2f} inches, which is not the page of the class: "
                   "the layout of the class was changed")
    fonts = fonts_of(doc)
    loose = [name for name, kind, embedded in fonts if not embedded]
    type3 = [name for name, kind, embedded in fonts if kind == "Type3"]
    rep.check(not loose, f"All {len(fonts)} fonts are embedded in the file", "Font(s) not embedded: " + ", ".join(loose[:8])
              + ". IEEE asks for every font to be embedded; the lines on the figures below name the file")
    if type3:
        rep.note(f"{len(type3)} font(s) of Type 3: " + ", ".join(type3[:8]), [TYPE3_ADVICE])
    else:
        rep.passed("No font is of Type 3")


def check_front(rep, code, access):
    rep.section("Abstract and index terms", "IEEE: the abstract is one paragraph of up to 250 words"
                + (", for IEEE Access of 150 to 250," if access else "") + " without abbreviations, footnotes or "
                "references and without displayed formulas or tables"
                + ("; 3 to 10 index terms in alphabetical order." if access else "; index terms as the journal asks."))
    found = environments(code, ["abstract"])
    if not found:
        rep.failed("No abstract (\\begin{abstract} ... \\end{abstract})")
    else:
        body = found[0][2].strip()
        count = len(words_of(body))
        low = ABSTRACT_MIN_ACCESS if access else 1
        rep.check(low <= count <= ABSTRACT_MAX, f"The abstract has {count} words",
                  f"The abstract has {count} words, and IEEE asks for " + (f"{low} to {ABSTRACT_MAX}" if access else f"at most {ABSTRACT_MAX}"))
        rep.check(not re.search(r"\n\s*\n|\\par\b", body), "The abstract is one paragraph", "The abstract has more than one paragraph")
        wrong = [what for what, pattern in (("a citation", r"\\cite\w*\b"), ("a footnote", r"\\footnote\b"),
                                            ("a reference to a label", r"\\(?:eq)?ref\b"),
                                            ("a formula on a line of its own", r"\\\[|\$\$|\\begin\{(?:equation|align|gather|multline)"),
                                            ("a table", r"\\begin\{tabular"))
                 if re.search(pattern, body)]
        rep.check(not wrong, "The abstract has no citation, footnote, table or formula on a line of its own",
                  "The abstract holds " + ", ".join(wrong))
        if "$" in body or "\\(" in body:
            rep.note("The abstract holds a formula in its text. Indexes show an abstract as plain text, where a formula "
                     "can come out garbled: see whether words can say it")
    found = environments(code, ["IEEEkeywords", "keywords"])
    if not found:
        rep.failed("No index terms (\\begin{IEEEkeywords} ... \\end{IEEEkeywords})")
        return
    terms = [" ".join(t.split()) for t in found[0][2].strip().rstrip(".").split(",") if t.strip()]
    plain = [" ".join(words_of(t)).casefold() for t in terms]
    ordered = plain == sorted(plain)
    if access:
        rep.check(TERMS_MIN <= len(terms) <= TERMS_MAX, f"{len(terms)} index terms", f"{len(terms)} index terms, and IEEE "
                  f"Access asks for {TERMS_MIN} to {TERMS_MAX}")
        rep.check(ordered, "The index terms are in alphabetical order", "The index terms are not in alphabetical order: "
                  + ", ".join(terms))
    else:
        rep.note(f"{len(terms)} index terms" + (", in alphabetical order" if ordered else ", not in alphabetical order")
                 + ". See what the journal asks for; many take their terms from the IEEE Thesaurus")


def check_floats(rep, code):
    rep.section("Figures and tables in the text", 'IEEE: the caption of a figure stands below it and the title of a '
                'table above it; "Fig." also at the start of a sentence, "Table" written out; a formula by its number '
                "alone. Checked besides: every figure and table has a label, and the text refers to it.")
    floats = environments(code, ["figure*", "figure", "table*", "table", "algorithm"])
    labels, unlabeled, misplaced = [], [], []
    for name, start, body in floats:
        kind = name.rstrip("*")
        label = re.search(r"\\label\{([^}]+)\}", body)
        where = f"the {kind} at line {line_of(code, start)}"
        if not label:
            unlabeled.append(where)
        else:
            labels.append((kind, label.group(1), line_of(code, start)))
        caption = body.find("\\caption")
        if caption < 0:
            misplaced.append(f"{where} has no caption")
        elif kind == "figure" and "\\includegraphics" in body and caption < body.find("\\includegraphics"):
            misplaced.append(f"{where} has its caption above the picture")
        elif kind == "table" and "\\begin{tabular" in body and caption > body.find("\\begin{tabular"):
            misplaced.append(f"{where} has its title below the table")
    counts = collections.Counter(kind for kind, _, _ in labels)
    summary = ", ".join(f"{n} {kind}{'s' if n != 1 else ''}" for kind, n in sorted(counts.items()))
    rep.check(not unlabeled, f"Every figure, table and algorithm has a label ({summary})", "Without a label, so the text "
              "cannot refer to it: " + ", ".join(unlabeled))
    rep.check(not misplaced, "Every caption of a figure stands below its picture and every title of a table above it",
              "; ".join(misplaced))
    referred = set()
    for m in re.finditer(r"\\(?:eq|auto|c|C)?ref\{([^}]+)\}", code):
        referred.update(key.strip() for key in m.group(1).split(","))
    lonely = [f"{kind} {label} (line {line})" for kind, label, line in labels if label not in referred]
    rep.check(not lonely, "The text refers to every figure, table and algorithm", "Never referred to in the text: " + ", ".join(lonely))
    written = [f"line {line_of(code, m.start())}: {m.group(0)}" for m in
               re.finditer(r"\b(?:Figure|Figures|figure|Tab\.|Tabs\.|Fig|Figs)[~ ]+\\ref\b", code)]
    rep.check(not written, 'Figures are referred to as "Fig." and tables as "Table"', 'IEEE writes "Fig." with a period, '
              'also at the start of a sentence, and "Table" in full', written[:8])
    equations = [f"line {line_of(code, m.start())}: {m.group(0)}" for m in
                 re.finditer(r"\b(?:Eqs?\.|Eqns?\.|equations?)[~ ]+(?:\\eqref\b|\(\\ref\b)", code)]
    rep.check(not equations, 'Formulas are referred to by their number alone, as in "(1)"', 'IEEE refers to a formula as '
              '"(1)", not as "Eq. (1)" or "equation (1)"; only at the start of a sentence it writes "Equation (1)"',
              equations[:8])
    headings = [f"line {line_of(code, m.start())}" for m in
                re.finditer(r"\\(?:sub)*section\*?\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\\(?:eq)?ref\b", code)]
    if headings:
        rep.failed("A heading holds \\ref (" + ", ".join(headings) + "). IEEE Access sets headings in capitals, "
                   "and a label in capitals is not found")


def type_sizes(page, scale):
    """Characters of a page by the size of their type in points, at the printed size."""
    sizes = collections.Counter()
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                letters = len(span["text"].strip())
                if letters:
                    sizes[round(span["size"] * scale * 2) / 2] += letters
    return sizes


def check_graphics(rep, folder, code, access):
    rep.section("The files of the figures", "IEEE: a figure is 3.5 in wide (one column) or 7.16 in (the page) and at "
                "most 8.5 in deep, with type of about 8 to 10 points at its printed size and all fonts embedded; "
                "images have at least 300 dots per inch, line art 600; files are PDF, EPS, PS, PNG or TIFF.")
    layout = LAYOUT["access" if access else "journal"]
    biographies = [(start, start + len(body)) for _, start, body in environments(code, ["IEEEbiography", "biography"])]
    wide_parts = [(start, start + len(body)) for _, start, body in environments(code, ["figure*", "table*"])]
    seen = 0
    for m in re.finditer(r"\\includegraphics\s*(?:\[([^\]]*)\])?\s*\{([^}]+)\}", code):
        option, name = m.group(1) or "", m.group(2).strip()
        line = line_of(code, m.start())
        photo = any(a <= m.start() <= b for a, b in biographies) or \
            any(m.start() < a and code[m.start():a].count("\\begin{") == 0 and a - m.start() < 400 for a, b in biographies)
        wide = any(a <= m.start() <= b for a, b in wide_parts)
        file = find_graphic(folder, code, name)
        if file is None:
            rep.failed(f"{name} (line {line}): the file is not there")
            continue
        seen += 1
        ending = file.suffix.lower()
        if ending not in VECTOR | RASTER | PHOTO_ONLY:
            rep.failed(f"{file.name}: IEEE does not take files of this kind. Use PDF, EPS, PS, PNG or TIFF")
            continue
        if ending in PHOTO_ONLY and not photo:
            rep.failed(f"{file.name}: IEEE takes JPEG files only for the photographs of authors. Use PNG or TIFF")
            continue
        if ending in UNMEASURED:
            rep.note(f"{file.name}: an EPS, PS or Metapost file, which this script cannot measure")
            continue
        target = PHOTO[0] if photo else printed_width(option, wide, layout)
        if ending in RASTER | PHOTO_ONLY:
            pixmap = pymupdf.Pixmap(str(file))
            if target is None:
                rep.note(f"{file.name}: {pixmap.width} by {pixmap.height} pixels; the script could not tell its printed "
                         f"width, and at the width of a column it has {pixmap.width / 3.5:.0f} dots per inch")
                continue
            dpi = pixmap.width / (target / INCH)
            what = f"{file.name}: {pixmap.width} by {pixmap.height} pixels, {dpi:.0f} dots per inch at {target / INCH:.2f} in"
            if dpi < PHOTO_DPI - 1:
                rep.failed(f"{what}. IEEE asks for at least {PHOTO_DPI}, and for {LINE_DPI} for line art")
            elif dpi < LINE_DPI - 1 and not photo:
                rep.note(f"{what}: enough for a photograph or an image with shades. Line art needs {LINE_DPI}, or a vector file")
            else:
                rep.passed(what)
            continue
        try:
            figure = pymupdf.open(file)
        except Exception as error:
            rep.failed(f"{file.name} cannot be read as a PDF: {error}")
            continue
        problems, notes = [], []
        if len(figure) != 1:
            problems.append(f"it has {len(figure)} pages, and a figure is one page")
        page = figure[0]
        width, height = page.rect.width, page.rect.height
        if target is None:
            target = width
            notes.append("the script could not tell its printed width and took the width of the file")
        scale = target / width
        if photo:
            if abs(width - PHOTO[0]) > WIDTH_TOLERANCE or abs(height - PHOTO[1]) > WIDTH_TOLERANCE:
                notes.append("a photograph of an author is 1 in by 1.25 in")
        elif abs(width - COLUMN) > WIDTH_TOLERANCE and abs(width - PAGE) > WIDTH_TOLERANCE:
            notes.append(f"the file is neither 3.5 in nor 7.16 in wide and is printed at {scale * 100:.0f} percent of its size")
        if height * scale > MAX_DEPTH + WIDTH_TOLERANCE:
            problems.append(f"it is {height * scale / INCH:.2f} in deep at its printed width, more than 8.5 in")
        fonts = fonts_of(figure)
        loose = [name for name, kind, embedded in fonts if not embedded]
        type3 = [name for name, kind, embedded in fonts if kind == "Type3"]
        if loose:
            problems.append("font(s) not embedded: " + ", ".join(loose[:5]) + ". Export the figure again with its "
                            "fonts embedded, or with its text converted to outlines")
        if type3:
            notes.insert(0, f"{len(type3)} font(s) of Type 3 (see the note under THE FILE)")
        sizes = type_sizes(page, scale)
        total = sum(sizes.values())
        described = "no type"
        if total:
            fitting = sum(n for size, n in sizes.items() if TYPE_MIN - TYPE_TOLERANCE <= size <= TYPE_MAX + TYPE_TOLERANCE)
            main = sorted(size for size, n in sizes.items() if n >= 0.1 * total and size >= TYPE_MIN - TYPE_TOLERANCE)
            described = "type of " + " and ".join(f"{size:g}" for size in main) + " pt" if main else "type of " + \
                ", ".join(f"{size:g}" for size in sorted(sizes)) + " pt"
            if fitting < TYPE_SHARE * total:
                problems.append(f"only {100 * fitting / total:.0f} percent of its type is of {TYPE_MIN:g} to {TYPE_MAX:g} pt at "
                                "the printed size (sizes: " + ", ".join(f"{size:g} pt" for size in sorted(sizes)) + ")")
            if min(sizes) < TYPE_SMALLEST - TYPE_TOLERANCE:
                problems.append(f"its smallest type is {min(sizes):g} pt at the printed size, too small to read")
        for image in page.get_image_info():
            box = pymupdf.Rect(image["bbox"])
            if box.width > 0:
                dpi = image["width"] / (box.width * scale / INCH)
                if dpi < PHOTO_DPI - 1:
                    problems.append(f"an image inside it has {dpi:.0f} dots per inch at the printed size")
        what = f"{file.name}: {width / INCH:.2f} by {height / INCH:.2f} in, {described}, " + \
            (f"{len(fonts)} font(s)" if loose else f"{len(fonts)} font(s) embedded")
        if problems:
            rep.failed(what, problems + notes)
        elif type3:
            rep.note(what, notes)
        else:
            rep.passed(what, notes)
    if not seen:
        rep.note("The paper includes no file of a figure")


def joined(log):
    """TeX breaks log lines at 79 characters. Join them, so that a message can be matched whole."""
    out, buf = [], ""
    for line in log.splitlines():
        buf += line
        if len(line) == 79:
            continue
        out.append(buf)
        buf = ""
    if buf:
        out.append(buf)
    return "\n".join(out)


def check_log(rep, path, access):
    rep.section(f"Build log ({path.name})")
    log = joined(path.read_text(encoding="utf-8", errors="replace"))
    release = re.search(r"LaTeX2e <([^>]+)>", log)
    engine = re.search(r"This is (\S+), Version ([\d.-]+)", log)
    if release:
        rep.note(f"Built with LaTeX {release.group(1)}" + (f", {engine.group(1)} {engine.group(2)}" if engine else ""))
    refs = sorted(set(re.findall(r"LaTeX Warning: Reference `([^']+)' on page", log)))
    cites = sorted(set(re.findall(r"Citation `([^']+)' on page", log)))
    twice = sorted(set(re.findall(r"LaTeX Warning: Label `([^']+)' multiply defined", log)))
    rerun = bool(re.search(r"Rerun to get|Label\(s\) may have changed|Please rerun", log))
    errors = re.findall(r"^(?:! .+|\S+:\d+: (?!warning).+)$", log, re.M)
    missing = sorted(set(re.findall(r"Missing character: There is no (\S+) ", log)))
    # The class of IEEE Access sets its own page head and title block a little too wide: IEEE's own sample
    # gives the same lines. They are reported "while \output is active" or at the line of \maketitle.
    title = re.search(r"Overfull \\hbox \(([\d.]+)pt too wide\) in paragraph at lines (\d+)--\2\n\[\]", log)
    own = [(float(x), a) for x, a in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\) in (?:paragraph|alignment) at lines (\d+)", log)]
    if access and title:
        own = [(x, a) for x, a in own if a != title.group(2)]
    head = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\) has occurred while \\output is active", log)]
    too_large = len(re.findall(r"Float too large for page", log))
    lost = len(re.findall(r"Float\(s\) lost|Too many unprocessed floats", log))
    rep.check(not refs, "No undefined reference", "Undefined reference(s): " + ", ".join(refs[:15]))
    rep.check(not cites, "No undefined citation", "Undefined citation(s): " + ", ".join(cites[:15]))
    rep.check(not twice, "No label is defined twice", "Label(s) defined twice: " + ", ".join(twice[:15]))
    rep.check(not rerun, "LaTeX does not ask for another run", "LaTeX asks for another run: the references are not settled")
    rep.check(not errors, "No error in the log", f"{len(errors)} error line(s) in the log, the first: " + (errors[0][:150] if errors else ""))
    rep.check(not missing, "No character is missing from a font", "Character(s) missing from a font: " + " ".join(missing[:20]))
    big = [(x, a) for x, a in own if x > OVERFULL_PT]
    if big:
        rep.failed(f"{len(big)} line(s) of the text are wider than their column, the widest by {max(x for x, _ in big):.1f} pt",
                   [f"near line {a} of the source: {x:.1f} pt" for x, a in big[:8]])
    else:
        rep.passed("No line of the text is wider than its column")
    if not access and any(x > OVERFULL_PT for x in head):
        rep.failed(f"The line at the top of the pages is wider than the page allows, by {max(head):.1f} pt: shorten the "
                   "short title or the name of the journal in \\markboth")
    if too_large or lost:
        rep.failed(f"{too_large + lost} figure(s) or table(s) are too large for a page or were lost")


def check_leftovers(rep, doc, final):
    rep.section("Draft leftovers" + ("" if final else " (they fail only with --final)"))
    placeholders, unresolved = [], []
    for number, page in enumerate(doc, 1):
        text = page.get_text()
        for m in PLACEHOLDER_RE.finditer(text):
            if not NOT_PLACEHOLDERS.match(m.group(0)):
                placeholders.append(f"page {number}: {' '.join(m.group(0).split())[:60]}")
        if re.search(r"(?<![?\w])\?\?(?![?\w])|\[\?\]", text):
            unresolved.append(str(number))
    rep.check(not unresolved, "No unresolved reference (??) or citation ([?]) is printed",
              "Unresolved references or citations (?? or [?]) are printed on page(s) " + ", ".join(unresolved))
    if placeholders:
        counts = collections.Counter(placeholders)       # keeps the order of the pages
        shown = list(counts)[:6]
        rest = len(placeholders) - sum(counts[entry] for entry in shown)
        lines = [entry + (f" ({counts[entry]} times)" if counts[entry] > 1 else "") for entry in shown]
        (rep.failed if final else rep.note)(f"{len(placeholders)} placeholder(s) in square brackets are still in the text",
                                            lines + ([f"and {rest} more"] if rest else []))
    else:
        rep.passed("No placeholder in square brackets is left")


JUDGEMENT = """\
WHAT A PERSON STILL HAS TO CHECK
  - The information for authors of the journal itself: its limits of length, its index terms, its fees.
  - Every source is real, was read, and is cited where the text uses it.
  - The abstract holds no abbreviations, and each abbreviation of the text is explained where it first appears.
  - The source file and the PDF hold the same content and name every author.
  - The files of the figures are named as IEEE asks (README.md of the folder ieee) when they are sent.
  - No figure depends on color alone, and each can be read in gray.
  - Content made by an artificial intelligence system is disclosed in the acknowledgment.
  - For IEEE Access: a biography for each author, and an ORCID identifier for the author who submits."""


def check_one(pdf: Path, final: bool) -> int:
    print(f"Paper check: {pdf}" + (", final" if final else ", draft"))
    if not pdf.is_file() or pdf.stat().st_size == 0:
        print(f"FAIL  {pdf} is missing or empty. Build the paper first (README.md of the folder ieee)")
        return 1
    try:
        doc = pymupdf.open(pdf)
    except Exception as error:
        print(f"FAIL  {pdf} cannot be read as a PDF: {error}")
        return 1
    tex = pdf.with_suffix(".tex")
    code = without_comments(tex.read_text(encoding="utf-8", errors="replace")) if tex.is_file() else None
    if code is not None:
        access = bool(re.search(r"\\documentclass(\[[^\]]*\])?\{ieeeaccess\}", code))
    else:
        access = round(doc[0].rect.width) == 576
    print("Format: " + ("IEEE Access (class ieeeaccess)" if access else "IEEE journal (class IEEEtran)"))
    rep = Report()
    check_file(rep, pdf, doc, access)
    if code is None:
        rep.section("The source")
        rep.failed(f"{tex.name} is not beside the PDF, so the abstract, the captions and the figures were not checked")
    else:
        check_front(rep, code, access)
        check_floats(rep, code)
        check_graphics(rep, pdf.parent, code, access)
    log = pdf.with_suffix(".log")
    if log.is_file():
        check_log(rep, log, access)
    check_leftovers(rep, doc, final)
    rep.print()
    print()
    c = rep.counts
    verdict = "the paper meets every point this script can measure" if not c["FAIL"] else "see the FAIL lines above"
    print(f"RESULT  {c['PASS']} passed, {c['FAIL']} failed, {c['NOTE']} notes: {verdict}")
    return 1 if c["FAIL"] else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check a paper of the folder ieee/ against what IEEE asks of an article.")
    parser.add_argument("pdf", type=Path, nargs="*", help="the paper as a PDF file, with its .tex file beside it "
                        "(default: every built paper-*.pdf in ieee/)")
    parser.add_argument("--final", action="store_true", help="also fail on placeholders in square brackets")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    papers = args.pdf or sorted((ROOT / "ieee").glob("paper-*.pdf"))
    if not papers:
        print("No built paper in ieee/. Build one first: cd ieee, then latexmk (README.md of that folder)")
        return 1
    worst = 0
    for number, pdf in enumerate(papers):
        if number:
            print()
            print("=" * 72)
        worst = max(worst, check_one(pdf, args.final))
    print()
    print(JUDGEMENT)
    return worst


if __name__ == "__main__":
    sys.exit(main())

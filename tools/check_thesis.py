#!/usr/bin/env python3
"""Check a thesis PDF against the Library's requirements for master's theses.

    python3 tools/check_thesis.py thesis.pdf            while writing
    python3 tools/check_thesis.py thesis.pdf --final    before handing in

The requirements are those of the Sojourner Truth Library, SUNY New Paltz,
at https://library.newpaltz.edu/policies/masters.html. The script measures
the finished PDF, so it works for a PDF from any program, and it reads
thesis.log beside the PDF when that file is there.

Each line of the report starts with one of three words:

    PASS   the PDF meets the point
    FAIL   the PDF does not meet it; the script ends with exit code 1
    NOTE   something a person has to look at or decide

--final also fails on what a draft may still hold: text in square brackets
that was never filled in, notes that start with a star, and blanks.

What a script cannot judge is listed at the end of the report: whether an
alt text says what its picture shows, whether the reading order makes
sense, and whether the committee names are right.

Needs Python 3.9 or later with PyMuPDF and pikepdf. INSTALL.md shows how to
install them, and tools/check_setup.py prints the commands for your computer.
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
try:
    import pikepdf
except ImportError:
    sys.exit("pikepdf is missing. INSTALL.md shows how to install it (\"Set up the checker of the finished PDF\"), "
             "and tools/check_setup.py prints the commands for this computer.")

REQUIREMENTS = "https://library.newpaltz.edu/policies/masters.html"

INCH = 72.0
MARGIN = 1.0 * INCH          # the Library: "Standard 1-inch margins on all sides."
MARGIN_TOLERANCE = 2.5       # points of ink allowed inside a margin: the tail of an italic f of Times at
                             # 12 points hangs 1.9 pt to the left of its line, in LaTeX as in Word, and
                             # one pixel of the drawn page is 0.75 pt
BODY_SIZE = 12.0             # the Library: "a 12-point font"
DOUBLE = 1.9                 # baseline distance of double-spaced text, in units of the type size, at least
OVERFULL_PT = 1.0            # a line that sticks out by less than this is not visible in print
RENDER_DPI = 96

# Typefaces the Library names, and the free typefaces that stand in for
# them where the named ones are not installed.
FAMILIES = [
    ("Times New Roman", True, ("timesnewroman",)),
    ("Arial", True, ("arial",)),
    ("Calibri", True, ("calibri",)),
    ("Times New Roman", False, ("texgyretermes", "liberationserif", "tinos", "nimbusroman", "nimbusromno9l", "times")),
    ("Arial", False, ("arimo", "liberationsans", "texgyreheros", "nimbussans", "helvetica")),
    ("Calibri", False, ("carlito",)),
]

STANDARD_NS = {"http://iso.org/pdf/ssn", "http://iso.org/pdf2/ssn"}
MATHML_NS = "http://www.w3.org/1998/Math/MathML"
STANDARD_TYPES = set("""Document DocumentFragment Part Art Sect Div BlockQuote Caption TOC TOCI Index NonStruct
    Private Aside Title FENote Sub P H H1 H2 H3 H4 H5 H6 L LI Lbl LBody Table TR TH TD THead TBody TFoot Span
    Quote Note Reference BibEntry Code Link Annot Ruby RB RT RP Warichu WT WP Figure Formula Form Em Strong
    Artifact""".split())

BULLETS = "•◦▪‣⁃∙●○■"
NUMBER_RE = re.compile(r"^\W*(?:page\s+)?([ivxlcdm]+|\d+)\W*$", re.I)
PLACEHOLDER_RE = re.compile(r"\[[A-Z][A-Za-z']+(?:[\s,][^\[\]]{1,120})?\]")
NOT_PLACEHOLDERS = re.compile(r"^\[(?:Online|Accessed|Software|Computer|Data|Dataset|Preprint|Video|Source)\b", re.I)


# --------------------------------------------------------------------------
# The report
# --------------------------------------------------------------------------
class Report:
    def __init__(self):
        self.sections = []
        self.counts = collections.Counter()

    def section(self, title, requirement=None):
        """requirement: the Library's own words, or a summary of them that starts with "asks for"."""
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
            if requirement and requirement.startswith("asks for"):
                print(f"  The Library {requirement}", file=out)
            elif requirement:
                print(f'  The Library: "{requirement}"', file=out)
            for status, text, details in lines:
                print(f"  {status}  {text}", file=out)
                for d in details:
                    print(f"          {d}", file=out)


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def roman_value(s):
    """Value of a roman numeral, or None when s is not one."""
    values = dict(i=1, v=5, x=10, l=50, c=100, d=500, m=1000)
    s = s.lower()
    if not s or any(c not in values for c in s):
        return None
    total = 0
    for a, b in zip(s, s[1:] + " "):
        v = values[a]
        total += -v if b in values and values[b] > v else v
    return total if to_roman(total) == s else None


def to_roman(n):
    out = ""
    for value, letters in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
                           (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= value:
            out += letters
            n -= value
    return out


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def plain(text):
    """Lower case, letters and digits only: for finding a phrase whatever its line breaks."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def pages_list(labels, limit=12):
    labels = list(dict.fromkeys(labels))
    shown = ", ".join(labels[:limit])
    return shown + (f" and {len(labels) - limit} more" if len(labels) > limit else "")


def font_key(name):
    name = re.sub(r"^[A-Z]{6}\+", "", name or "")
    return re.sub(r"[^a-z0-9]", "", name.lower())


def font_family(name):
    """(family the Library names, True if it is that typeface itself) or (None, False)."""
    key = font_key(name)
    for family, exact, needles in FAMILIES:
        if any(key.startswith(n) for n in needles):
            return family, exact
    return None, False


def font_display(name):
    name = re.sub(r"^[A-Z]{6}\+", "", name or "?")
    # a long name can arrive cut off inside its style word: TeXGyreTermesMath-Regula
    head, hyphen, tail = name.rpartition("-")
    if hyphen and tail and any(word.startswith(tail) for word in ("Regular", "BoldItalic", "Italic", "Oblique")):
        name = head
    # style words at the end; "Roman" only after a hyphen (Times-Roman), since it is part of the
    # family in TimesNewRomanPSMT and LMRoman12
    name = re.sub(r"(?:[-,_ ]?(?:Regular|BoldItalic|Bold|Italic|Oblique|PSMT|PS|MT)|-Roman)+$", "", name)
    name = re.sub(r"^LM(?=[A-Z])", "Latin Modern ", name).replace("TeXGyre", "TeX Gyre ")
    name = re.sub(r"(?<=[a-z])(?=[A-Z])(?<!Te)", " ", name)
    return squash(name) or "?"


def luminance(rgb):
    def channel(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def hex_color(rgb):
    return "#%02X%02X%02X" % tuple(rgb)


# --------------------------------------------------------------------------
# Reading the pages
# --------------------------------------------------------------------------
class Row:
    """The text that stands on one baseline of a page."""

    def __init__(self, y):
        self.y = y
        self.spans = []

    def finish(self):
        self.spans.sort(key=lambda s: s["bbox"][0])
        self.x0 = min(s["bbox"][0] for s in self.spans)
        self.x1 = max(s["bbox"][2] for s in self.spans)
        self.top = min(s["bbox"][1] for s in self.spans)
        self.bottom = max(s["bbox"][3] for s in self.spans)
        self.text = squash(" ".join(s["text"] for s in self.spans))
        sizes = collections.Counter()
        for s in self.spans:
            sizes[round(s["size"], 1)] += len(s["text"].replace(" ", ""))
        self.size = sizes.most_common(1)[0][0] if sizes else 0.0
        self.chars = sum(sizes.values())
        self.size_share = sizes[self.size] / self.chars if self.chars else 0.0


class PageInfo:
    def __init__(self, doc, index):
        page = doc[index]
        self.index = index
        self.width, self.height = page.rect.width, page.rect.height
        try:
            self.label = page.get_label() or ""
        except Exception:
            self.label = ""
        flags = pymupdf.TEXT_PRESERVE_LIGATURES | pymupdf.TEXT_PRESERVE_WHITESPACE
        data = page.get_text("dict", flags=flags)
        self.spans = []
        horizontal = []
        for block in data.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                dx, dy = line.get("dir", (1, 0))
                for span in line.get("spans", []):
                    if not span.get("text", "").strip():
                        continue
                    self.spans.append(span)
                    if abs(dy) < 0.01 and dx > 0.99:
                        horizontal.append(span)
        horizontal.sort(key=lambda s: s["origin"][1])
        self.rows = []
        for span in horizontal:
            y = span["origin"][1]
            if self.rows and abs(self.rows[-1].y - y) <= 0.6:
                self.rows[-1].spans.append(span)
            else:
                row = Row(y)
                row.spans.append(span)
                self.rows.append(row)
        for row in self.rows:
            row.finish()
        self.text = "\n".join(r.text for r in self.rows)
        # The printed page number: a number alone on the lowest or the highest line of the page.
        self.number_row = None
        self.printed = None
        for row, zone in ((self.rows[-1], lambda r: r.y > self.height - 1.25 * INCH),
                          (self.rows[0], lambda r: r.y < 1.25 * INCH)) if self.rows else ():
            m = NUMBER_RE.match(row.text)
            if m and zone(row) and len(row.text) <= 14:
                self.number_row, self.printed = row, m.group(1)
                break

    @property
    def name(self):
        """How the report names the page: its printed number, and its place in the file."""
        shown = self.printed or self.label
        return f"{shown} (PDF page {self.index + 1})" if shown and shown != str(self.index + 1) else f"{self.index + 1}"


def ink_margins(page, info):
    """Distance in points from each edge of the page to the nearest ink: (left, top, right, bottom).

    The page is drawn and its pixels are read, so letters, lines and pictures all count and
    invisible text does not. The printed page number is left out."""
    pix = page.get_pixmap(dpi=RENDER_DPI, colorspace=pymupdf.csGRAY, alpha=False)
    w, h, stride = pix.width, pix.height, pix.stride
    data = bytearray(pix.samples.translate(_INK_TABLE))
    scale = RENDER_DPI / 72.0
    if info.number_row is not None:
        r = info.number_row
        x0, x1 = max(0, int((r.x0 - 3) * scale)), min(w, int((r.x1 + 3) * scale) + 1)
        for y in range(max(0, int((r.top - 2) * scale)), min(h, int((r.bottom + 2) * scale) + 1)):
            data[y * stride + x0:y * stride + x1] = b"\xff" * (x1 - x0)
    white = b"\xff" * w
    top = bottom = None
    left, right = w, 0
    for y in range(h):
        row = bytes(data[y * stride:y * stride + w])
        if row == white:
            continue
        if top is None:
            top = y
        bottom = y
        left = min(left, w - len(row.lstrip(b"\xff")))
        right = max(right, len(row.rstrip(b"\xff")))
    if top is None:
        return None
    return (left / scale, top / scale, (w - right) / scale, (h - 1 - bottom) / scale)


_INK_TABLE = bytes(255 if v >= 250 else 0 for v in range(256))


# --------------------------------------------------------------------------
# The structure tree (the tags)
# --------------------------------------------------------------------------
class Tags:
    def __init__(self, pdf):
        self.pdf = pdf
        root = pdf.Root
        self.tree = root.get("/StructTreeRoot")
        self.elements = []      # (element, type, namespace, depth) in document order
        self.namespaces = {}
        self.rolemap = {}
        self.page_of = {p.objgen: i for i, p in enumerate(pdf.pages)}
        if self.tree is None:
            return
        if "/RoleMap" in self.tree:
            self.rolemap = {str(k): str(v) for k, v in self.tree.RoleMap.items()}
        for ns in self.tree.get("/Namespaces", []):
            self.namespaces[str(ns.get("/NS", ""))] = ns
        seen = set()
        self._walk(self.tree.get("/K"), 0, seen)

    def _walk(self, node, depth, seen):
        stack = [(node, depth)]
        while stack:
            node, depth = stack.pop()
            if isinstance(node, pikepdf.Array):
                for kid in reversed(list(node)):
                    stack.append((kid, depth))
                continue
            if not isinstance(node, pikepdf.Dictionary) or "/S" not in node:
                continue
            if node.is_indirect:
                if node.objgen in seen:
                    continue
                seen.add(node.objgen)
            kind, ns = self.resolve(node)
            self.elements.append((node, kind, ns, depth))
            kids = node.get("/K")
            if isinstance(kids, (pikepdf.Array, pikepdf.Dictionary)):
                stack.append((kids, depth + 1))

    def resolve(self, element):
        """The standard structure type that an element stands for, through the role maps."""
        kind = str(element.S)[1:]
        ns = str(element.NS.get("/NS", "")) if "/NS" in element else None
        for _ in range(20):
            if ns in STANDARD_NS or ns == MATHML_NS:
                break
            if ns is None:
                if kind in STANDARD_TYPES or "/" + kind not in self.rolemap:
                    break
                kind = self.rolemap["/" + kind][1:]
                continue
            entry = self.namespaces.get(ns)
            target = entry.get("/RoleMapNS", {}).get("/" + kind) if entry is not None else None
            if target is None:
                break
            if isinstance(target, pikepdf.Array):
                kind, ns = str(target[0])[1:], str(target[1].get("/NS", ""))
            else:
                kind, ns = str(target)[1:], None
        return kind, ns

    def descendants(self, element):
        out, stack, seen = [], [element.get("/K")], set()
        while stack:
            node = stack.pop()
            if isinstance(node, pikepdf.Array):
                stack.extend(reversed(list(node)))
            elif isinstance(node, pikepdf.Dictionary) and "/S" in node:
                if node.is_indirect:
                    if node.objgen in seen:
                        continue
                    seen.add(node.objgen)
                out.append((node,) + self.resolve(node))
                stack.append(node.get("/K"))
        return out

    def page_index(self, element):
        """Index of the page on which an element starts, or None."""
        stack = [element]
        for _ in range(4000):
            if not stack:
                break
            node = stack.pop()
            if isinstance(node, pikepdf.Array):
                stack.extend(reversed(list(node)))
            elif isinstance(node, pikepdf.Dictionary):
                pg = node.get("/Pg")
                if pg is not None and pg.objgen in self.page_of:
                    return self.page_of[pg.objgen]
                stack.append(node.get("/K"))
        return None

    def list_numbering(self, element):
        """The ListNumbering attribute of a list (Unordered, Ordered, Disc, Decimal, ...), or None."""
        found = []

        def read(attributes):
            if isinstance(attributes, pikepdf.Array):
                for a in attributes:
                    read(a)
            elif isinstance(attributes, pikepdf.Dictionary) and "/ListNumbering" in attributes:
                found.append(str(attributes["/ListNumbering"])[1:])

        read(element.get("/A"))
        classes = element.get("/C")
        classmap = self.tree.get("/ClassMap") if self.tree is not None else None
        if not found and classes is not None and classmap is not None:
            for name in (list(classes) if isinstance(classes, pikepdf.Array) else [classes]):
                if isinstance(name, pikepdf.Name):
                    read(classmap.get(str(name)))
        return found[0] if found else None

    @staticmethod
    def text_of(element, key):
        value = element.get(key)
        return squash(str(value)) if value is not None else ""


# --------------------------------------------------------------------------
# The checks
# --------------------------------------------------------------------------
def check_document(rep, doc, pages):
    rep.section("Documents", "The thesis should be submitted as a single PDF, including the title and thesis approval pages.")
    rep.passed(f"One PDF file of {len(pages)} pages, PDF version {doc.metadata.get('format', '?').replace('PDF ', '')}, not encrypted")
    if len(pages) < 3:
        rep.failed("The file has fewer than three pages, so it cannot hold a title page, an approval page and a text")
        return
    title = plain(pages[0].text)
    missing = [words for words in ("In Partial Fulfillment of the Requirements for the Degree of",
                                   "State University of New York", "New Paltz", "The Department of")
               if plain(words) not in title]
    if not re.search(r"\bmaster of [a-z]+", title):
        missing.append("the name of the degree, such as Master of Science")
    rep.check(not missing, "Page 1 is a title page with the wording of the Library's sample: the degree, the department "
              "and the university", "Page 1 does not read like the Library's sample title page. Missing: " + "; ".join(missing))
    approval = plain(pages[1].text)
    missing = [words for words in ("hereby recommend acceptance of this thesis", "thesis committee", "Thesis Advisor",
                                   "Submitted in partial fulfillment of the requirements for the",
                                   "State University of New York at New Paltz")
               if plain(words) not in approval]
    rep.check(not missing, "Page 2 is the committee approval page with the wording of the Library's sample",
              "Page 2 does not read like the Library's sample approval page. Missing: " + "; ".join(missing))
    # counted in the text with its punctuation: without it, "this thesis. [Advisor Name]" reads as one more advisor
    members = len(re.findall(r"\bthesis (?:advisor|committee member)\b", squash(pages[1].text).lower()))
    if not missing:
        if members >= 2:
            rep.passed(f"The approval page names {members} committee members with their roles")
        else:
            rep.note(f"The approval page names {members} committee member(s); a committee usually has an advisor and "
                     "at least one more member")
    return


def check_signatures(rep, doc, pages):
    """The Library wants typed names and no signatures on the approval page."""
    if len(pages) < 2:
        return
    page = doc[1]
    lines = 0
    for d in page.get_drawings():
        r = d.get("rect")
        if r is not None and r.width > 100 and r.height < 3:
            lines += 1
    blanks = len(re.findall(r"_{5,}", pages[1].text))
    images = len(page.get_images(full=True))
    if lines or blanks or images:
        what = []
        if lines or blanks:
            what.append(f"{lines + blanks} ruled line(s) that look like signature lines")
        if images:
            what.append(f"{images} picture(s), perhaps a scanned signature")
        rep.note("The approval page holds " + " and ".join(what) + ". The Library asks for typed names and no "
                 "signatures there; the signatures go on the SOAR release form")
    else:
        rep.passed("The approval page has typed names and no signature lines (signatures go on the SOAR release form)")


def check_margins(rep, doc, pages):
    rep.section("Margins", "Standard 1-inch margins on all sides.")
    sizes = collections.Counter((round(p.width), round(p.height)) for p in pages)
    (w, h), n = sizes.most_common(1)[0]
    if len(sizes) == 1 and (w, h) == (612, 792):
        rep.passed("Every page is US Letter, 8.5 by 11 inches, upright")
    elif len(sizes) == 1:
        rep.note(f"Every page is {w / 72:.2f} by {h / 72:.2f} inches. The Library names no paper size; US Letter "
                 "(8.5 by 11) is the one its margins assume")
    else:
        odd = [p.name for p in pages if (round(p.width), round(p.height)) != (w, h)]
        rep.note(f"{len(odd)} page(s) differ in size from the others ({w / 72:.2f} by {h / 72:.2f} inches): {pages_list(odd)}")
    sides = ("left", "top", "right", "bottom")
    smallest = [None] * 4
    inside = []
    empty = []
    for p in pages:
        m = ink_margins(doc[p.index], p)
        if m is None:
            empty.append(p.name)
            continue
        for i, value in enumerate(m):
            if smallest[i] is None or value < smallest[i][0]:
                smallest[i] = (value, p.name)
            if value < MARGIN - MARGIN_TOLERANCE:
                inside.append(f"page {p.name}: {sides[i]} margin {value / 72:.2f} in ({MARGIN - value:.0f} pt of ink inside it)")
    if inside:
        rep.failed(f"Ink reaches into the 1-inch margin in {len(inside)} place(s)", inside[:12] +
                   ([f"and {len(inside) - 12} more"] if len(inside) > 12 else []))
    elif all(smallest):
        measured = ", ".join(f"{side} {value / 72:.2f} in" for side, (value, _) in zip(sides, smallest))
        rep.passed("No page has ink inside the 1-inch margins. The pages were drawn and their pixels read; the page "
                   f"number in the bottom margin is left out, and {MARGIN_TOLERANCE / 72:.2f} in is allowed for the "
                   "overhang of single letters such as j and f", ["Nearest ink to each edge on any page: " + measured])
        wide = [f"{side} {value / 72:.2f} in" for side, (value, _), extra in zip(sides, smallest, (0.1, 0.25, 0.1, 0.25))
                if value > MARGIN + extra * INCH]
        if wide:
            rep.note("The margins are wider than 1 inch: " + ", ".join(wide) + " at the fullest page")
    if empty:
        rep.note(f"{len(empty)} page(s) are empty: {pages_list(empty)}")
    numbers = [p for p in pages if p.number_row is not None]
    if numbers:
        low = min(p.height - p.number_row.bottom for p in numbers)
        rep.note(f"The page number stands in the bottom margin, {low / 72:.2f} in above the edge of the paper. "
                 "The Library asks for a number on each page and does not say where")


def check_typeface(rep, doc, pages):
    rep.section("Typeface", "Times new roman, calibri, or arial; double-spaced, with a 12-point font.")
    # fonts embedded?
    fonts = {}
    for p in pages:
        for f in doc.get_page_fonts(p.index, full=True):
            fonts[f[0]] = f
    loose = sorted({font_display(f[3]) for f in fonts.values() if f[1] in ("n/a", "")})
    rep.check(not loose, f"All {len(fonts)} fonts are embedded in the file",
              "Font(s) not embedded, so the text can look different on another computer: " + ", ".join(loose))
    by_font = collections.Counter()
    by_size = collections.Counter()
    family_of = {}               # name as shown -> (family the Library names, exact)
    total = 0
    for p in pages:
        for s in p.spans:
            n = len(s["text"].replace(" ", ""))
            shown = font_display(s["font"])
            family_of.setdefault(shown, font_family(s["font"]))
            by_font[shown] += n
            by_size[round(s["size"], 1)] += n
            total += n
    if not total:
        rep.failed("The PDF holds no text that can be read: it may be a scan")
        return None
    families = collections.Counter()
    exact = collections.Counter()
    for name, n in by_font.items():
        family, is_exact = family_of[name]
        families[family] += n
        if is_exact:
            exact[family] += n
    family, n = families.most_common(1)[0]
    used = [name for name, _ in by_font.most_common() if family_of[name][0] == family]
    others = [f"{name} {100 * k / total:.1f}%" for name, k in by_font.most_common()
              if family_of[name][0] != family and k / total >= 0.001]
    share = 100 * n / total
    if family is None:
        rep.failed(f"The text is set in {by_font.most_common(1)[0][0]}, which is not Times New Roman, Calibri or Arial")
    elif exact[family] >= 0.9 * n:
        rep.passed(f"The text is set in {family} ({share:.0f}% of all characters)")
    else:
        rep.note(f"The text is set in {used[0]} ({share:.0f}% of all characters), a free stand-in for {family}. "
                 f"Build the PDF on a computer that has {family} for the copy you hand in, or ask the Library "
                 "whether the stand-in is accepted")
    if others:
        rep.note("Other fonts, by share of characters: " + ", ".join(others[:8]) +
                 ". Code in a typewriter font and symbols in a math font are usual")
    body = by_size.most_common(1)[0][0]
    near = sum(k for size, k in by_size.items() if abs(size - body) <= 0.15)
    smaller = sum(k for size, k in by_size.items() if size < body - 0.15)
    larger = sum(k for size, k in by_size.items() if size > body + 0.15)
    text = (f"{100 * near / total:.0f}% of the characters are {body:g} pt; {100 * smaller / total:.0f}% are smaller "
            f"(footnotes, tables, labels in figures, code; the smallest is {min(by_size):g} pt) and "
            f"{100 * larger / total:.0f}% are larger (headings)")
    rep.check(abs(body - BODY_SIZE) <= 0.15, "The text is 12 pt: " + text, f"The text is {body:g} pt, not 12 pt: " + text)
    if min(by_size) < 7.0:
        rep.note(f"The smallest text is {min(by_size):g} pt, which is hard to read in print")
    # line spacing: distance between the baselines of consecutive lines of running text
    pitches = collections.Counter()
    for p in pages:
        text_width = p.width - 2 * MARGIN
        # running text: full lines in the body size; not the dotted lines of the contents and the lists
        rows = [r for r in p.rows if abs(r.size - body) <= 0.15 and r.size_share >= 0.8 and r.chars >= 25
                and r.x1 - r.x0 >= 0.6 * text_width and not re.search(r"(?:\. ?){5,}", r.text)]
        for a, b in zip(rows, rows[1:]):
            gap = b.y - a.y
            if 0.8 * body <= gap <= 3.2 * body and not re.match(r"(Figure|Table|Listing|Algorithm)\s+[A-Z0-9]", a.text):
                pitches[round(gap * 2) / 2] += 1
    if not pitches:
        rep.note("No running text was found to measure the line spacing")
        return body
    pairs = sum(pitches.values())
    mode, _ = pitches.most_common(1)[0]
    double = sum(k for g, k in pitches.items() if g >= DOUBLE * body - 0.25)
    single = sum(k for g, k in pitches.items() if g < 1.4 * body)
    middle = pairs - double - single
    text = (f"lines of running text are {mode:g} pt apart, baseline to baseline, which is {mode / body:.2f} times "
            f"the type size ({100 * double / pairs:.0f}% of {pairs} measured pairs of lines)")
    if mode >= DOUBLE * body - 0.25:
        rep.passed("Double-spaced: " + text)
    else:
        rep.failed("Not double-spaced: " + text + f". Double spacing is {2 * body:g} pt or more for {body:g} pt type")
    if single or middle:
        parts = []
        if single:
            parts.append(f"{100 * single / pairs:.0f}% single-spaced")
        if middle:
            parts.append(f"{100 * middle / pairs:.0f}% in between")
        rep.note("Not double-spaced: " + " and ".join(parts) + " of the measured pairs. Captions, footnotes, tables, "
                 "code and the entries of the bibliography are single-spaced in most theses; the Library's page "
                 "lists no exceptions, so ask if in doubt")
    return body


def check_arrangement(rep, doc, pages):
    rep.section("Arrangement", "Pagination must be correct (each page numbered). The main text is preceded by the "
                               "title page and thesis approval page.")
    unnumbered = [p for p in pages if p.printed is None]
    front_unprinted = [p for p in unnumbered if p.index < 2]
    missing = [p for p in unnumbered if p.index >= 2]
    if missing:
        rep.failed(f"{len(missing)} page(s) carry no printed page number: PDF page(s) "
                   + pages_list([str(p.index + 1) for p in missing]))
    else:
        rep.passed(f"Every page after the approval page carries a printed page number ({len(pages) - 2} pages)")
    if len(front_unprinted) == 2 or (len(pages) > 1 and pages[0].printed is None):
        which = "title page and the approval page" if len(front_unprinted) == 2 else "title page"
        rep.note(f"The {which} are counted and carry no printed number, as in the Library's sample pages. "
                 "If your committee wants the number printed there, the template has a switch for it")
    # the sequence: lower-case roman for the front matter, then arabic from 1
    values = []
    for p in pages:
        if p.printed is None:
            values.append(None)
        elif p.printed.isdigit():
            values.append(("arabic", int(p.printed)))
        else:
            v = roman_value(p.printed)
            values.append(("roman", v) if v else None)
    problems = []
    first_arabic = next((i for i, v in enumerate(values) if v and v[0] == "arabic"), None)
    for i, v in enumerate(values):
        if v is None:
            continue
        style, n = v
        if style == "roman":
            if first_arabic is not None and i > first_arabic:
                problems.append(f"PDF page {i + 1}: roman number {pages[i].printed} after the arabic numbers began")
            elif n != i + 1:
                problems.append(f"PDF page {i + 1} is numbered {pages[i].printed}; counting from the title page it is {to_roman(i + 1)}")
        else:
            expected = i - first_arabic + 1
            if n != expected:
                problems.append(f"PDF page {i + 1} is numbered {n}; counting from the first arabic page it is {expected}")
    if first_arabic is None:
        problems.append("no page with an arabic number was found")
    elif values[first_arabic][1] != 1:
        problems.append(f"the arabic numbers begin with {values[first_arabic][1]}, not 1")
    if problems:
        rep.failed("The page numbers are not in sequence", problems[:10])
    else:
        front = first_arabic
        rep.passed(f"The numbers run without a gap: i to {to_roman(front)} for the {front} pages before the text "
                   f"(the title page is i), then 1 to {len(pages) - front}")
    labels = [p.label for p in pages]
    if any(labels):
        wrong = [f"PDF page {p.index + 1}: printed {p.printed}, label {p.label}" for p in pages
                 if p.printed is not None and p.label and p.label.lower() != p.printed.lower()]
        rep.check(not wrong, "The page labels of the PDF agree with the printed numbers, so a PDF reader shows and "
                  "jumps to the same numbers", "Page labels of the PDF differ from the printed numbers", wrong[:8])
    else:
        rep.note("The PDF has no page labels, so a PDF reader counts the title page as 1 and its numbers differ from "
                 "the printed ones. This is a convenience, not a requirement")
    if first_arabic is not None:
        if first_arabic >= 2:
            rep.passed(f"The main text starts on PDF page {first_arabic + 1}, after the title page, the approval page "
                       f"and {first_arabic - 2} more pages of front matter")
        else:
            rep.failed("The main text is not preceded by a title page and an approval page")


def check_accessibility(rep, doc, pdf, pages, tags, final):
    rep.section("Accessibility", "asks for: a title for the document; the language set to English; headings and "
                "structural tags for navigation; alt text for images and figures; clearly formatted tables with "
                "headers; bullets or numbers for formatted lists; colors with adequate contrast to their background.")
    root = pdf.Root
    # title
    title = squash(doc.metadata.get("title") or "")
    shown = bool(root.get("/ViewerPreferences", {}).get("/DisplayDocTitle", False))
    if not title:
        rep.failed("Title: the PDF has no document title in its properties")
    elif PLACEHOLDER_RE.search(title):
        (rep.failed if final else rep.note)(f"Title: the document title is still the placeholder {title}")
    else:
        rep.passed(f"Title: the document title is set ({title[:70]})")
    if title and not shown:
        rep.note("Title: the PDF does not ask the reader program to show the title in the window bar (DisplayDocTitle)")
    # language
    lang = str(root.get("/Lang", "") or "")
    if lang.lower().startswith("en"):
        rep.passed(f"Language: set to English ({lang})")
    elif lang:
        rep.failed(f"Language: set to {lang}, not to English")
    else:
        rep.failed("Language: the PDF does not state its language")
    # tags
    marked = bool(root.get("/MarkInfo", {}).get("/Marked", False))
    if tags.tree is None or not tags.elements:
        rep.failed("Tags: the PDF is not tagged, so a screen reader finds no headings, lists, tables or alt texts in it")
        rep.note("Headings, alt texts, table headers and lists were not checked, because they live in the tags")
        check_contrast(rep, doc, pages)
        return
    rep.check(marked, f"Tags: the PDF is tagged ({len(tags.elements)} structure elements)",
              "Tags: the PDF has a structure tree but does not declare itself tagged (MarkInfo)")
    kinds = collections.Counter(kind for _, kind, ns, _ in tags.elements if ns != MATHML_NS)
    # headings
    levels = []
    for element, kind, ns, _ in tags.elements:
        m = re.fullmatch(r"H([1-6])", kind)
        if m and ns != MATHML_NS:
            levels.append((int(m.group(1)), element))
    if not levels:
        rep.failed("Headings: no heading is tagged as a heading (H1 to H6)")
    else:
        count = collections.Counter(level for level, _ in levels)
        summary = ", ".join(f"{count[k]} of level {k}" for k in sorted(count))
        skips = []
        previous = 0
        for level, element in levels:
            if level > previous + 1:
                where = tags.page_index(element)
                skips.append(f"level {previous or 'none'} is followed by level {level}"
                             + (f" on page {pages[where].name}" if where is not None else "")
                             + (f": {tags.text_of(element, '/T')[:50]}" if tags.text_of(element, '/T') else ""))
            previous = level
        if skips:
            rep.failed(f"Headings: {len(levels)} tagged headings ({summary}), but a level is skipped in {len(skips)} place(s)",
                       skips[:8])
        else:
            rep.passed(f"Headings: {len(levels)} headings are tagged and no level is skipped ({summary})")
    outline = len(doc.get_toc(simple=True))
    if outline:
        rep.passed(f"Navigation: {outline} bookmarks")
    else:
        rep.note("Navigation: the PDF has no bookmarks")
    # figures
    figures = [(e, kind) for e, kind, ns, _ in tags.elements if kind == "Figure" and ns != MATHML_NS]
    without = [e for e, _ in figures if not (tags.text_of(e, "/Alt") or tags.text_of(e, "/ActualText"))]
    captions = set()
    for p in pages:
        for r in p.rows:
            m = re.match(r"(Figure|Fig\.)\s+((?:[A-Z]\.)?\d+(?:\.\d+)*)[:.](?=\s|$)", r.text)
            if m and r.x1 - r.x0 > 60 and not re.search(r"(?:\. ?){5,}", r.text):
                captions.add(m.group(2))
    images = sum(len(doc.get_page_images(p.index, full=True)) for p in pages)
    # A caption whose float holds no tagged figure, table, formula, code or list: its picture was left out.
    orphans = []
    content = {"Figure", "Table", "Formula", "Code", "L"}
    for element, kind, ns, _ in tags.elements:
        if kind != "Caption" or ns == MATHML_NS:
            continue
        parent = element.get("/P")
        if parent is None or "/S" not in parent or tags.resolve(parent)[0] in content | {"Document", "Sect", "Part", "Art", "Div"}:
            continue
        if not any(k in content for _, k, n in tags.descendants(parent) if n != MATHML_NS):
            i = tags.page_index(element)
            orphans.append(pages[i].name if i is not None else "?")
    if orphans:
        rep.failed(f"Alt text: {len(orphans)} caption(s) stand beside a picture that is not in the tags, on page(s) "
                   f"{pages_list(orphans)}. A picture without alt text is left out of the tags, so a screen reader "
                   "never learns that it exists (in LaTeX: a tikzpicture without alt={...})")
    if without:
        where = [pages[i].name for i in (tags.page_index(e) for e in without) if i is not None]
        rep.failed(f"Alt text: {len(without)} of {len(figures)} tagged figures have no alt text"
                   + (f", on page(s) {pages_list(where)}" if where else ""))
    elif len(figures) < len(captions):
        rep.failed(f"Alt text: the text has {len(captions)} figure captions and the tags hold only {len(figures)} "
                   "figures. A picture without alt text is left out of the tags, so a screen reader never learns that "
                   "it exists (in LaTeX: a tikzpicture without alt={...})")
    elif not figures and images:
        rep.failed(f"Alt text: the PDF holds {images} picture(s) and none is tagged as a figure with alt text")
    elif figures:
        rep.passed(f"Alt text: all {len(figures)} tagged figures have alt text ({len(captions)} figure captions "
                   "were found in the text)")
    else:
        rep.note("Alt text: the PDF holds no figures")
    short, names = [], []
    for e, _ in figures:
        alt = tags.text_of(e, "/Alt")
        i = tags.page_index(e)
        where = f"page {pages[i].name if i is not None else '?'}: {alt[:60]}"
        if re.search(r"\.(png|jpe?g|gif|pdf|svg|eps|tiff?|bmp|webp)$", alt, re.I):
            names.append(where)
        elif alt and len(alt) < 25:
            short.append(where)
    if names:
        rep.failed(f"Alt text: {len(names)} alt text(s) are a file name, which is what LaTeX writes when a picture "
                   "is included without alt={...}", names[:8])
    if short:
        rep.note(f"Alt text: {len(short)} alt text(s) are very short", short[:8])
    # formulas
    formulas = [e for e, kind, ns, _ in tags.elements if kind == "Formula" and ns != MATHML_NS]
    if formulas:
        bare = []
        mathml = 0
        for e in formulas:
            has_mathml = any(ns == MATHML_NS for _, _, ns in tags.descendants(e)) or "/AF" in e
            mathml += has_mathml
            if not (tags.text_of(e, "/Alt") or tags.text_of(e, "/ActualText") or has_mathml):
                bare.append(e)
        if bare:
            where = [pages[i].name for i in (tags.page_index(e) for e in bare) if i is not None]
            rep.failed(f"Formulas: {len(bare)} of {len(formulas)} formulas have neither alt text nor MathML"
                       + (f", on page(s) {pages_list(where)}" if where else ""))
        else:
            rep.passed(f"Formulas: all {len(formulas)} formulas carry alt text" + (f", and {mathml} also carry MathML"
                       if mathml else ""))
    # tables
    tables = [e for e, kind, ns, _ in tags.elements if kind == "Table" and ns != MATHML_NS]
    if tables:
        headless = []
        headers = 0
        for e in tables:
            n = sum(1 for _, kind, ns in tags.descendants(e) if kind == "TH" and ns != MATHML_NS)
            headers += n
            if n == 0:
                headless.append(e)
        if headless:
            where = [pages[i].name for i in (tags.page_index(e) for e in headless) if i is not None]
            rep.failed(f"Tables: {len(headless)} of {len(tables)} tables have no header cells"
                       + (f", on page(s) {pages_list(where)}" if where else ""))
        else:
            rep.passed(f"Tables: all {len(tables)} tables have header cells ({headers} header cells, "
                       f"{kinds['TD']} data cells)")
    else:
        rep.note("Tables: the tags hold no table. If the thesis has tables, they are not tagged as tables")
    # lists
    lists = [e for e, kind, ns, _ in tags.elements if kind == "L" and ns != MATHML_NS]
    items = kinds["LI"]
    # A line that starts with a bullet has to belong to an item of a bulleted list that starts on the same page.
    items_on = collections.Counter()
    for e in lists:
        if tags.list_numbering(e) in (None, "None", "Unordered", "Disc", "Circle", "Square"):
            for node, kind, ns in tags.descendants(e):
                if kind == "LI" and ns != MATHML_NS:
                    items_on[tags.page_index(node)] += 1
    typed = []
    for p in pages:
        bullets = sum(1 for r in p.rows if r.text[:1] in BULLETS and len(r.text) > 3)
        if bullets > items_on[p.index]:
            typed.append(p.name)
    if typed:
        rep.failed(f"Lists: lines start with a bullet that is typed by hand, not made by a list, on page(s) "
                   f"{pages_list(typed)}. A screen reader does not announce such lines as a list")
    elif lists and items:
        rep.passed(f"Lists: {len(lists)} lists with {items} items are tagged as lists, and no bullet is typed by "
                   "hand. Numbers typed by hand are not detected")
    elif not lists:
        rep.note("Lists: the PDF holds no lists")
    else:
        rep.failed(f"Lists: {len(lists)} lists are tagged but they hold no list items")
    check_contrast(rep, doc, pages)
    # declared standard
    try:
        part = str(pdf.open_metadata().get("pdfuaid:part") or "")
    except Exception:
        part = ""
    if part:
        rep.note(f"The file declares itself PDF/UA-{part}, the ISO standard for accessible PDF. A validator such as "
                 "veraPDF tests that claim rule by rule (see the README)")
    else:
        rep.note("The file does not declare the PDF/UA standard. The Library does not ask for it by name")


def check_contrast(rep, doc, pages):
    """Text against the color behind it (WCAG 2.1: 4.5 to 1, or 3 to 1 for large text)."""
    scale = RENDER_DPI / 72.0
    worst = None
    low = []
    checked = 0
    strokes = collections.Counter()
    for p in pages:
        page = doc[p.index]
        pix = None
        for s in p.spans:
            rgb = ((s["color"] >> 16) & 255, (s["color"] >> 8) & 255, s["color"] & 255)
            large = s["size"] >= 18 or (s["size"] >= 14 and s["flags"] & 16)
            need = 3.0 if large else 4.5
            if pix is None:
                pix = page.get_pixmap(dpi=RENDER_DPI, colorspace=pymupdf.csRGB, alpha=False)
                samples, stride, w, h = pix.samples, pix.stride, pix.width, pix.height
            x0, y0, x1, y1 = s["bbox"]
            px0, px1 = max(0, int(x0 * scale)), min(w, int(x1 * scale) + 1)
            py0, py1 = max(0, int(y0 * scale)), min(h, int(y1 * scale) + 1)
            if px1 - px0 < 2 or py1 - py0 < 2:
                continue
            region = b"".join(samples[y * stride + 3 * px0:y * stride + 3 * px1] for y in range(py0, py1))
            if region.count(b"\xff") >= 0.62 * len(region):
                background = (255, 255, 255)
            else:
                colors = collections.Counter()
                for i in range(0, len(region) - 2, 3):
                    colors[(region[i] & 0xF8, region[i + 1] & 0xF8, region[i + 2] & 0xF8)] += 1
                background = None
                for color, _ in colors.most_common(6):
                    if contrast(color, rgb) >= 1.25:
                        background = color
                        break
                if background is None:
                    background = colors.most_common(1)[0][0]
            ratio = contrast(rgb, background)
            checked += 1
            if worst is None or ratio < worst[0]:
                worst = (ratio, p.name, s["text"].strip()[:40], rgb, background)
            if ratio < need:
                low.append(f"page {p.name}: \"{s['text'].strip()[:40]}\" is {hex_color(rgb)} on {hex_color(background)}, "
                           f"{ratio:.1f} to 1 (needs {need:g})")
        for d in page.get_drawings():
            color = d.get("color")
            if color and (d.get("width") or 0) > 0:
                rgb = tuple(int(round(255 * c)) for c in color[:3])
                if 1.1 <= contrast(rgb, (255, 255, 255)) < 3.0:      # white lines are separators on a tint
                    strokes[hex_color(rgb)] += 1
    if not checked:
        return
    if low:
        rep.failed(f"Contrast: {len(low)} piece(s) of text have too little contrast with what is behind them",
                   low[:10] + ([f"and {len(low) - 10} more"] if len(low) > 10 else [])
                   + ["tools/check_colors.py measures a color before you use it, for example: "
                      'python3 tools/check_colors.py "200,30,30"'])
    else:
        rep.passed(f"Contrast: all {checked} pieces of text reach 4.5 to 1 against what is behind them (3 to 1 for "
                   f"large text). The lowest is {worst[0]:.1f} to 1, on page {worst[1]}")
    if strokes:
        colors = ", ".join(f"{c} ({n} lines)" for c, n in strokes.most_common(5))
        rep.note("Contrast: some drawn lines are lighter than 3 to 1 against white: " + colors + ". That is fine for "
                 "grid lines and outlines of tinted boxes, and not for a line that carries data "
                 "(tools/check_colors.py measures a color)")


def check_leftovers(rep, pages, final):
    rep.section("Draft leftovers" + ("" if final else " (they fail only with --final)"))
    mark = rep.failed if final else rep.note
    placeholders = []
    stars = []
    blanks = []
    unresolved = []
    for p in pages:
        for m in PLACEHOLDER_RE.finditer(p.text):
            if not NOT_PLACEHOLDERS.match(m.group(0)):
                placeholders.append((p.name, m.group(0)))
        for s in p.spans:
            if s["text"].lstrip().startswith("*") and s["flags"] & 16:
                stars.append(p.name)
        if re.search(r"_{5,}", p.text):
            blanks.append(p.name)
        if re.search(r"(?<![?\w])\?\?(?![?\w])|\[\?\]", p.text):
            unresolved.append(p.name)
    if unresolved:
        rep.failed(f"Unresolved references or citations (?? or [?]) are printed on page(s) {pages_list(unresolved)}")
    else:
        rep.passed("No unresolved reference (??) or citation ([?]) is printed")
    if placeholders:
        examples = list(dict.fromkeys(f"page {name}: {' '.join(text.split())[:60]}" for name, text in placeholders))
        mark(f"{len(placeholders)} placeholder(s) in square brackets are still in the text", examples[:6] +
             ([f"and {len(examples) - 6} more"] if len(examples) > 6 else []))
    else:
        rep.passed("No placeholder in square brackets is left")
    if stars:
        mark(f"{len(stars)} star note(s) are printed, on page(s) {pages_list(stars)}. "
             "tools/notes.py lists them from thesis.aux")
    else:
        rep.passed("No star note is left")
    if blanks:
        mark(f"Blanks (_____) for values that are not known yet are printed on page(s) {pages_list(blanks)}")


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


# "Infinite glue shrinkage found in box being split", with a line break allowed at any letter:
# the engine breaks a long log line wherever it reaches its limit.
SPLIT_REPORT = r"\n?".join(re.escape(c) for c in "Infinite glue shrinkage found in box")


def log_errors(log):
    """The error lines of a log, and the reports that LaTeX raises on purpose and steps over.

    An error line starts with "! ", or with file:line: when the build ran with -file-line-error.
    The LaTeX kernel reads the marks of a page by splitting a copy of it. A page that ends inside a
    long table holds glue that can shrink without limit, so TeX reports "Infinite glue shrinkage
    found in box being split" there, and LaTeX carries on. LuaTeX before 1.24 writes the report as
    an error, LuaTeX 1.24 with LaTeX 2025-11-01 writes it with the word "ignored:", and LaTeX
    2026-11-01 does not write it at all.
    """
    errors, stepped_over = [], []
    for m in re.finditer(r"^(?:! .+|\S+:\d+: (?!warning).+)$", log, re.M):
        report = re.search(SPLIT_REPORT, log[m.start():m.end() + 60])
        if report and report.start() < len(m.group(0)):
            stepped_over.append(m.group(0))
        else:
            errors.append(m.group(0))
    return errors, stepped_over


def check_log(rep, path):
    rep.section(f"Build log ({path.name})")
    log = joined(path.read_text(encoding="utf-8", errors="replace"))
    release = re.search(r"LaTeX2e <([^>]+)>", log)
    engine = re.search(r"This is (\S+), Version ([\d.]+)(?: \(([^)]+)\))?", log)
    if release:
        rep.note(f"Built with LaTeX {release.group(1)}" + (f", {engine.group(1)} {engine.group(2)}" if engine else "")
                 + (f" ({engine.group(3)})" if engine and engine.group(3) else ""))
    refs = sorted(set(re.findall(r"LaTeX Warning: Reference `([^']+)' on page", log)))
    cites = sorted(set(re.findall(r"Citation `([^']+)' on page", log)))
    twice = sorted(set(re.findall(r"LaTeX Warning: Label `([^']+)' multiply defined", log)))
    rerun = bool(re.search(r"Rerun to get|Label\(s\) may have changed|Please rerun", log))
    errors, ignored = log_errors(log)
    missing = sorted(set(re.findall(r"Missing character: There is no (\S+) ", log)))
    wide = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)", log)]
    high = [float(x) for x in re.findall(r"Overfull \\vbox \(([\d.]+)pt too high\)", log)]
    too_large = len(re.findall(r"Float too large for page", log))
    no_alt = len(re.findall(r"Alternative text for graphic is missing", log))
    # thesis-setup.tex turns the errors of LaTeX's template code into warnings while it sets the headings
    templates = re.findall(r"^LaTeX template Warning: (.+)$", log, re.M)
    rep.check(not refs, "No undefined reference", "Undefined reference(s): " + ", ".join(refs[:15]))
    rep.check(not cites, "No undefined citation", "Undefined citation(s): " + ", ".join(cites[:15]))
    rep.check(not twice, "No label is defined twice", "Label(s) defined twice: " + ", ".join(twice[:15]))
    rep.check(not rerun, "LaTeX does not ask for another run", "LaTeX asks for another run: the references or the "
              "contents are not settled")
    rep.check(not errors, "No error in the log", f"{len(errors)} error line(s) in the log, the first: "
              + (errors[0][:150] if errors else ""))
    if ignored:
        rep.note(f"{len(ignored)} report(s) of infinite shrink where a long table crosses a page. LaTeX raises them "
                 "itself and carries on, up to the release 2025-11-01; the pages are not affected")
    rep.check(not missing, "No character is missing from a font", "Character(s) missing from a font: " + " ".join(missing[:20]))
    big = [x for x in wide if x > OVERFULL_PT]
    if big:
        rep.failed(f"{len(big)} line(s) or picture(s) are wider than the text, the widest by {max(big):.1f} pt "
                   "(search the log for Overfull)")
    elif wide:
        rep.note(f"{len(wide)} line(s) are wider than the text by at most {max(wide):.2f} pt, which does not show in print")
    else:
        rep.passed("No line or picture is wider than the text")
    if high:
        rep.failed(f"{len(high)} page(s) or box(es) are too high, the worst by {max(high):.1f} pt: something that "
                   "cannot break does not fit on its page")
    if too_large:
        rep.failed(f"{too_large} figure(s) or table(s) are too large for a page")
    if no_alt:
        rep.failed(f"{no_alt} picture(s) are included without alt text (search the log for: Alternative text)")
    if templates:
        rep.failed(f"The heading settings of thesis-setup.tex do not fit this LaTeX release ({len(templates)} "
                   f"warning(s) of LaTeX's template code, the first: {templates[0][:90].rstrip('.')}). Set "
                   "\\thesisheadings to plain in thesis.tex, or build with the TeX Live release the template was "
                   "tested with (see the README)")


JUDGEMENT = """\
WHAT A PERSON STILL HAS TO CHECK
  - Each alt text says what its picture shows, with the numbers a reader needs.
  - A screen reader reads the pages in a sensible order (try one, or the tags panel of a PDF editor).
  - No information is carried by color alone: lines and bars also differ in pattern or shape.
  - The names, roles and departments on the approval page, and the wording of the degree.
  - The SOAR Thesis Release Form is signed and scanned as its own PDF.
  The Library asks for departmental guidance on accessibility and cannot repair a PDF itself."""


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a thesis PDF against the SUNY New Paltz Library requirements "
                                     "for master's theses (" + REQUIREMENTS + ").")
    parser.add_argument("pdf", type=Path, help="the thesis as a PDF file")
    parser.add_argument("--final", action="store_true", help="also fail on placeholders, star notes and blanks")
    parser.add_argument("--log", type=Path, help="the LaTeX log to read (default: the .log file beside the PDF, if any)")
    parser.add_argument("--no-log", action="store_true", help="do not read a log")
    args = parser.parse_args(argv)
    # A report that goes to a file on Windows must not stop at a character
    # that the code page of the system does not have.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if not args.pdf.is_file() or args.pdf.stat().st_size == 0:
        print(f"FAIL  {args.pdf} is missing or empty")
        return 1
    try:
        doc = pymupdf.open(args.pdf)
        pdf = pikepdf.open(args.pdf)
    except Exception as error:
        print(f"FAIL  {args.pdf} cannot be read as a PDF: {error}")
        return 1
    if doc.needs_pass:
        print(f"FAIL  {args.pdf} is protected by a password. The Library needs a PDF that opens without one")
        return 1
    pages = [PageInfo(doc, i) for i in range(len(doc))]
    tags = Tags(pdf)
    rep = Report()
    check_document(rep, doc, pages)
    check_signatures(rep, doc, pages)
    check_margins(rep, doc, pages)
    check_typeface(rep, doc, pages)
    check_arrangement(rep, doc, pages)
    check_accessibility(rep, doc, pdf, pages, tags, args.final)
    check_leftovers(rep, pages, args.final)
    log = args.log or args.pdf.with_suffix(".log")
    if not args.no_log:
        if log.is_file():
            check_log(rep, log)
        elif args.log:
            rep.section("Build log")
            rep.failed(f"{log} is not there")

    print(f"Thesis check: {args.pdf} ({len(pages)} pages)" + (", final" if args.final else ", draft"))
    print(f"Requirements: {REQUIREMENTS}")
    rep.print()
    print()
    print(JUDGEMENT)
    print()
    c = rep.counts
    verdict = "the PDF meets every point this script can measure" if not c["FAIL"] else "see the FAIL lines above"
    print(f"RESULT  {c['PASS']} passed, {c['FAIL']} failed, {c['NOTE']} notes: {verdict}")
    return 1 if c["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())

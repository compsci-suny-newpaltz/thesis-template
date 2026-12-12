#!/usr/bin/env python3
"""Measure which colors a chart or a diagram can use.

    python3 tools/check_colors.py                    every color style of thesis-setup.tex
    python3 tools/check_colors.py reds               one style
    python3 tools/check_colors.py "200,30,30"        a color of your own (red, green, blue from 0 to 255)
    python3 tools/check_colors.py "#1f77b4" teal     colors as web codes or by name
    python3 tools/check_colors.py blues2 reds3 "#e69f00"
                                                     several colors: can they stand side by side?
    python3 tools/check_colors.py --on "blues2!40" dInk
                                                     a color on a background other than the white page

(py tools\\check_colors.py on Windows.) It needs Python 3.8 or later and
nothing else, and it does not need LaTeX.

A color is three numbers ("200,30,30"), a web code ("#c81e1e"), a name
that thesis-setup.tex defines (reds3, dInk), one of the color names LaTeX
brings (red, teal, lightgray) or a mix as you write it in a picture
("blues2!40" is 40 percent of blues2 on white). Put a color in quotation
marks: without them a command line reads the number sign as the start of
a comment, and PowerShell splits the three numbers at the commas. The
word gray is a style of the template and a color name of LaTeX: alone it
shows both, and among other colors it is the color of LaTeX.

What is measured

  Contrast with the page. The Library asks for "colors with adequate
  contrast to their background" and points to the Web Content
  Accessibility Guidelines 2.1. Their level AA asks for a contrast ratio
  of 4.5 to 1 for text, 3 to 1 for text of 18 points or more (14 points
  when bold), and 3 to 1 for the lines, marks and bars a reader needs to
  understand a figure. Black on white is 21 to 1.

  Whether two colors can be told apart: with full color vision, with the
  three kinds of color vision deficiency (protanopia and deuteranopia,
  the two red-green kinds that about one man in twelve has in some
  degree, and the rare tritanopia), and in a black-and-white print. The
  script simulates how each color is seen and measures the distance of
  the two colors in a color space in which equal distances look about
  equally large. A distance of 100 is black against white.

The limits for telling colors apart are a rule of thumb of this
template, not part of any standard: 15 or more with full color vision,
8 or more with protanopia and deuteranopia (6 to 8 counts as weak, less
than 6 as alike). Steps of one color are judged as steps: each has to
be lighter than the one before by 6 or more.

Each line of the report starts with one of three words:

    PASS   within the limits
    FAIL   a color that lines and marks cannot use on this background, or
           two colors of a set that look alike; the script ends with
           exit code 1
    NOTE   worth knowing: a weak pair, or two colors that print as the
           same gray. A dash pattern, a mark or a fill pattern then has
           to carry the difference, as the styles "series a" to "series
           d" and "bars a" to "bars d" of the template do.

Formulas: contrast ratio and relative luminance as defined in the Web
Content Accessibility Guidelines 2.1; the Oklab color space of B.
Ottosson (2020); the simulation of color vision deficiencies of G. M.
Machado, M. M. Oliveira and L. A. F. Fernandes, "A physiologically-based
model for simulation of color vision deficiency", IEEE Transactions on
Visualization and Computer Graphics 15(6), 2009, at full severity.
"""
import argparse
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETUP = "thesis-setup.tex"

TEXT = 4.5              # contrast that text needs
GRAPHIC = 3.0           # contrast that lines, marks and bars need (and text from 18 pt)
APART = 15.0            # full color vision: two colors of a set differ by this much or more
CLEAR = 8.0             # protanopia, deuteranopia: clearly apart
WEAK = 6.0              # ... below this the two are alike
STEP = 6.0              # steps of one color: each lighter than the one before by this much
SAME_GRAY = 5.0         # black-and-white print: less than this is the same gray (CIE lightness)
ONE_HUE = 40.0          # hues within this many degrees count as one color in steps
NO_HUE = 0.03           # chroma below this is a gray

VIEWS = (("protan", "protanopia"), ("deutan", "deuteranopia"), ("tritan", "tritanopia"))
# Rows of the matrices of Machado, Oliveira and Fernandes (2009) for severity 1.0, applied to linear RGB.
SEEN_AS = {
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritan": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}

# The color names that the LaTeX package xcolor defines (and TikZ with it), as red, green, blue from 0 to 1.
LATEX_NAMES = {
    "black": (0, 0, 0), "darkgray": (0.25, 0.25, 0.25), "gray": (0.5, 0.5, 0.5), "lightgray": (0.75, 0.75, 0.75),
    "white": (1, 1, 1), "red": (1, 0, 0), "green": (0, 1, 0), "blue": (0, 0, 1), "cyan": (0, 1, 1),
    "magenta": (1, 0, 1), "yellow": (1, 1, 0), "brown": (0.75, 0.5, 0.25), "lime": (0.75, 1, 0),
    "olive": (0.5, 0.5, 0), "orange": (1, 0.5, 0), "pink": (1, 0.75, 0.75), "purple": (0.75, 0, 0.25),
    "teal": (0, 0.5, 0.5), "violet": (0.5, 0, 0.5),
}


class Problem(Exception):
    pass


# --- the measures -----------------------------------------------------------

def linear(rgb):
    """sRGB values from 0 to 255 as linear light from 0 to 1."""
    # The guidelines print the threshold 0.03928; for whole numbers from 0 to 255 it gives the same result.
    return tuple(c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb)


def luminance(rgb):
    r, g, b = linear(rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    """Contrast ratio of two colors, from 1 (the same) to 21 (black on white)."""
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def oklab(lin):
    """Oklab coordinates (lightness, green to red, blue to yellow) of a color in linear RGB."""
    r, g, b = lin
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def seen(rgb, view=None):
    """The color in linear RGB as a reader sees it: view is None, protan, deutan or tritan."""
    lin = linear(rgb)
    if view is None:
        return lin
    rows = SEEN_AS[view]
    return tuple(min(1.0, max(0.0, sum(row[k] * lin[k] for k in range(3)))) for row in rows)


def difference(a, b, view=None):
    """How far apart two colors look: the distance in Oklab times 100."""
    return 100 * math.dist(oklab(seen(a, view)), oklab(seen(b, view)))


def lightness(rgb):
    """CIE lightness from 0 (black) to 100 (white): what a black-and-white print keeps of a color."""
    y = luminance(rgb)
    return 116 * y ** (1 / 3) - 16 if y > 216 / 24389 else 24389 / 27 * y


def hue_and_chroma(rgb):
    lab = oklab(linear(rgb))
    return math.degrees(math.atan2(lab[2], lab[1])) % 360, math.hypot(lab[1], lab[2])


# --- reading colors ---------------------------------------------------------

DEFINE = re.compile(r"\\definecolor\s*\{([^{}]+)\}\s*\{([^{}]+)\}\s*\{([^{}]+)\}(.*)")
LET = re.compile(r"\\colorlet\s*\{([^{}]+)\}\s*\{([^{}]+)\}")
SAYS = re.compile(r"%\s*([0-9]+(?:\.[0-9]+)?)\s*:\s*1\b")


def from_model(model, spec, where):
    try:
        if model == "RGB":
            rgb = tuple(float(v) for v in spec.split(","))
        elif model == "HTML":
            rgb = tuple(int(spec.strip()[k:k + 2], 16) for k in (0, 2, 4))
        elif model == "rgb":
            rgb = tuple(255 * float(v) for v in spec.split(","))
        elif model == "gray":
            rgb = (255 * float(spec),) * 3
        else:
            return None
    except ValueError:
        raise Problem(f"{where}: cannot read the color values {spec!r}")
    if len(rgb) != 3 or min(rgb) < 0 or max(rgb) > 255:
        raise Problem(f"{where}: {spec!r} is not three values in the range of the model {model}")
    return rgb


def read_setup(path):
    """The colors that a LaTeX file defines: name to (rgb, line number, contrast its comment states)."""
    colors, unread = {}, []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise Problem(f"cannot read {path}: {error}")
    for number, line in enumerate(lines, 1):
        if line.lstrip().startswith("%"):
            continue
        found = DEFINE.search(line)
        if found:
            name, model, spec, rest = (part.strip() for part in found.groups())
            rgb = from_model(model, spec, f"{path.name} line {number}")
            if rgb is None:
                unread.append((name, model, number))
                continue
            stated = SAYS.search(rest)
            colors[name] = (rgb, number, float(stated.group(1)) if stated else None)
            continue
        found = LET.search(line.split("%", 1)[0])
        if found and "!" not in found.group(2) and found.group(2).strip() in colors:
            colors[found.group(1).strip()] = (colors[found.group(2).strip()][0], number, None)
    return colors, unread


def styles_of(colors):
    """Names for which the colors name1 to name4 are defined, in the order of the file."""
    names = []
    for name in colors:
        if name.endswith("1") and all(name[:-1] + digit in colors for digit in "234"):
            names.append(name[:-1])
    return names


def parse_color(text, known):
    """A color written as 200,30,30 or #c81e1e or a name or a mix such as reds3!40 or reds3!40!blues1."""
    text = text.strip()
    if "!" in text:
        parts = [part.strip() for part in text.split("!")]
        if len(parts) % 2 == 0:
            parts.append("white")               # reds3!40 is reds3!40!white
        result = parse_color(parts[0], known)
        for k in range(1, len(parts), 2):
            try:
                share = float(parts[k]) / 100
            except ValueError:
                raise Problem(f"{text!r}: {parts[k]!r} is not a percentage")
            if not 0 <= share <= 1:
                raise Problem(f"{text!r}: the percentage has to be from 0 to 100")
            other = parse_color(parts[k + 1], known)
            result = tuple(share * a + (1 - share) * b for a, b in zip(result, other))
        return result
    if text in known:
        return known[text][0]
    if text in LATEX_NAMES:
        return tuple(255 * v for v in LATEX_NAMES[text])
    code = text.lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{6}", code) and (text.startswith("#") or not code.isdigit()):
        return tuple(int(code[k:k + 2], 16) for k in (0, 2, 4))
    if re.fullmatch(r"#[0-9a-fA-F]{3}", text):
        return tuple(int(c * 2, 16) for c in code)
    if "," in text:
        try:
            rgb = tuple(float(v) for v in text.split(","))
        except ValueError:
            rgb = ()
        if len(rgb) == 3 and all(0 <= v <= 255 for v in rgb):
            return rgb
        raise Problem(f"{text!r}: write a color as three numbers from 0 to 255, for example \"200,30,30\"")
    raise Problem(f"{text!r} is not a color: write three numbers (\"200,30,30\"), a web code (\"#c81e1e\"), "
                  f"a name that {SETUP} defines, or a color name of LaTeX")


def rejoined(words):
    """Three numbers in a row are one color: PowerShell hands 200,30,30 over as 200 30 30."""
    out, k = [], 0
    while k < len(words):
        three = words[k:k + 3]
        if len(three) == 3 and all(w.isdigit() and int(w) <= 255 for w in three):
            out.append(",".join(three))
            k += 3
        else:
            out.append(words[k])
            k += 1
    return out


def show(rgb):
    """The values as they are measured, and the nearest web code. A mix can lie between two whole numbers."""
    whole = tuple(int(math.floor(v + 0.5)) for v in rgb)
    return ",".join(f"{v:.1f}".rstrip("0").rstrip(".") for v in rgb), "#%02x%02x%02x" % whole


def ratio(value):
    """A contrast ratio cut to two decimals, never rounded up past a limit."""
    return f"{math.floor(value * 100) / 100:.2f} to 1"


def use_of(value):
    if value >= TEXT:
        return "PASS", "text, lines, marks and fills"
    if value >= GRAPHIC:
        return "PASS", "lines, marks and fills; text only from 18 points (14 points bold)"
    return "FAIL", "too light for lines, marks or text: a fill only, with a dark outline and a label"


# --- the report -------------------------------------------------------------

class Report:
    def __init__(self):
        self.counts = {"PASS": 0, "FAIL": 0, "NOTE": 0}

    def line(self, status, text):
        self.counts[status] += 1
        print(f"  {status}   {text}")

    def title(self, text):
        print()
        print(text)


def all_pairs(count):
    return [(i, j) for i in range(count) for j in range(i + 1, count)]


def is_one_hue(colors):
    """True for steps of one color: only grays, or colors of one hue. Grays beside colors are a mixed set."""
    hues = [hue for hue, chroma in map(hue_and_chroma, colors) if chroma >= NO_HUE]
    if not hues:
        return True
    if len(hues) < len(colors):
        return False
    return max(min(abs(a - b), 360 - abs(a - b)) for a in hues for b in hues) <= ONE_HUE


def table_of_pairs(colors, labels):
    width = max(len(a) + len(b) for a in labels for b in labels) + 5
    print(f"         {'pair':<{width}} {'full':>6} {'protan':>7} {'deutan':>7} {'tritan':>7} {'gray print':>11}")
    for i in range(len(colors)):
        for j in range(i + 1, len(colors)):
            a, b = colors[i], colors[j]
            row = [difference(a, b)] + [difference(a, b, view) for view, _ in VIEWS]
            name = labels[i] + " and " + labels[j]
            print(f"         {name:<{width}} {row[0]:>6.1f} {row[1]:>7.1f} {row[2]:>7.1f} {row[3]:>7.1f} "
                  f"{abs(lightness(a) - lightness(b)):>11.0f}")


def some(found):
    """The first three of a list of (distance, label, label), in words."""
    listed = ", ".join(f"{a} and {b} ({value:.1f})" for value, a, b in sorted(found)[:3])
    return listed + (f" and {len(found) - 3} more" if len(found) > 3 else "")


def judge_apart(rep, colors, labels, what, pairs):
    """The pairs of a set of colors that are not steps of one color: can each be told apart?"""
    full = [(difference(colors[i], colors[j]), labels[i], labels[j]) for i, j in pairs]
    red_green = [min((difference(colors[i], colors[j], "protan"), labels[i], labels[j], "protanopia"),
                     (difference(colors[i], colors[j], "deutan"), labels[i], labels[j], "deuteranopia"))
                 for i, j in pairs]
    blue_yellow = [(difference(colors[i], colors[j], "tritan"), labels[i], labels[j]) for i, j in pairs]
    alike = [pair for pair in full if pair[0] < APART]
    same = [pair[:3] for pair in red_green if pair[0] < WEAK]
    if alike:
        rep.line("FAIL", f"{what}: {some(alike)} look alike (the limit is {APART:.0f}). Take colors that "
                         "differ more in hue or in lightness.")
    if same:
        rep.line("FAIL", f"{what}: with protanopia or deuteranopia, {some(same)} are the same color (the "
                         f"limit is {WEAK:.0f}). Make one of the two clearly lighter than the other, or take "
                         "another hue.")
    if alike or same:
        return
    a, b, c = min(full), min(red_green), min(blue_yellow)
    rep.line("PASS", f"{what}: every pair can be told apart; closest pairs: {a[1]} and {a[2]} with full color "
                     f"vision ({a[0]:.1f}, limit {APART:.0f}), {b[1]} and {b[2]} with {b[3]} ({b[0]:.1f}, limit "
                     f"{CLEAR:.0f}), {c[1]} and {c[2]} with tritanopia ({c[0]:.1f}).")
    weak = [pair[:3] for pair in red_green if pair[0] < CLEAR]
    if weak:
        rep.line("NOTE", f"weak with protanopia or deuteranopia: {some(weak)} (clear from {CLEAR:.0f}). The "
                         "dash pattern, the mark or the fill pattern has to help.")
    rare = [pair for pair in blue_yellow if pair[0] < WEAK]
    if rare:
        rep.line("NOTE", f"alike with tritanopia, the rare blue-yellow kind: {some(rare)}.")


def judge_gray(rep, colors, labels, pairs):
    """The same pairs in a black-and-white print."""
    grays = [(abs(lightness(colors[i]) - lightness(colors[j])), labels[i], labels[j]) for i, j in pairs]
    same = [g for g in grays if g[0] < SAME_GRAY]
    if same:
        listed = ", ".join(f"{a} and {b}" for _, a, b in same[:3]) + (" and others" if len(same) > 3 else "")
        rep.line("NOTE", f"in a black-and-white print {listed} are the same gray: there only the dash "
                         "pattern, the mark or the fill pattern tells them apart.")
    else:
        low = min(grays)
        rep.line("PASS", f"in a black-and-white print all differ; the closest are {low[1]} and {low[2]} "
                         f"({low[0]:.0f} of 100 steps of lightness).")


def judge_set(rep, colors, labels, what, pairs=False):
    """Can the colors of a set be told apart? Writes lines of the report."""
    if len(colors) < 2:
        return
    if is_one_hue(colors):
        light = [oklab(linear(c))[0] * 100 for c in colors]
        steps = [light[k + 1] - light[k] for k in range(len(light) - 1)]
        up, down = all(s > 0 for s in steps), all(s < 0 for s in steps)
        smallest = min(abs(s) for s in steps)
        at = [abs(s) for s in steps].index(smallest)
        if not (up or down):
            rep.line("FAIL", f"{what}: steps of one color, but not in the order of their lightness. Order them "
                             "from dark to light, so that the order of the series can be read from the shade.")
        elif smallest < STEP:
            rep.line("FAIL", f"{what}: steps of one color, and {labels[at]} and {labels[at + 1]} are too close "
                             f"(lightness differs by {smallest:.1f}, the limit is {STEP:.0f}).")
        else:
            rep.line("PASS", f"{what}: steps of one color from {'dark to light' if up else 'light to dark'}; "
                             f"the smallest step is {smallest:.1f} (limit {STEP:.0f}), "
                             f"from {labels[at]} to {labels[at + 1]}.")
    else:
        judge_apart(rep, colors, labels, what, all_pairs(len(colors)))
    judge_gray(rep, colors, labels, all_pairs(len(colors)))
    if pairs:
        table_of_pairs(colors, labels)


def judge_families(rep, known, families):
    """Colors of different one-color styles that are two or more steps apart: the rule for mixing them."""
    colors, labels, place = [], [], []
    for name in families:
        for step in range(1, 5):
            colors.append(known[f"{name}{step}"][0])
            labels.append(f"{name}{step}")
            place.append((name, step))
    pairs = [(i, j) for i, j in all_pairs(len(colors))
             if place[i][0] != place[j][0] and abs(place[i][1] - place[j][1]) >= 2]
    rep.title("Steps of different one-color styles that are two or more steps apart (reds1 beside greens3)")
    judge_apart(rep, colors, labels, f"all {len(pairs)} pairs", pairs)
    judge_gray(rep, colors, labels, pairs)


def judge_color(rep, label, rgb, background, stated=None, may_be_fill=False):
    """One line for one color. A light color that the setup defines beside the styles may be meant as a fill."""
    value = contrast(rgb, background)
    status, use = use_of(value)
    if status == "FAIL" and may_be_fill:
        status = "NOTE"
    numbers, code = show(rgb)
    rep.line(status, f"{label:<11} {numbers:>11}  {code}  {ratio(value):>10}   {use}")
    if stated is not None and abs(stated - value) > 0.051:
        rep.line("NOTE", f"the comment beside {label} states {stated}:1, the measured contrast is "
                         f"{ratio(value)}: correct the comment.")


def selftest():
    """The measures against values that are known from their sources."""
    checks = [
        ("black on white is 21 to 1", abs(contrast((0, 0, 0), (255, 255, 255)) - 21) < 1e-9),
        ("a color against itself is 1 to 1", abs(contrast((90, 20, 200), (90, 20, 200)) - 1) < 1e-12),
        ("gray 118 on white is 4.54 to 1", abs(contrast((118, 118, 118), (255, 255, 255)) - 4.5422) < 1e-3),
        ("gray 119 on white is below 4.5 to 1", contrast((119, 119, 119), (255, 255, 255)) < 4.5),
        ("pure red on white is 3.9985 to 1, printed as 3.99", abs(contrast((255, 0, 0), (255, 255, 255)) - 3.9985) < 1e-4
         and ratio(contrast((255, 0, 0), (255, 255, 255))) == "3.99 to 1"),
        ("Oklab of white is 1, 0, 0", math.dist(oklab(linear((255, 255, 255))), (1, 0, 0)) < 1e-6),
        ("Oklab of pure red", math.dist(oklab(linear((255, 0, 0))), (0.627955, 0.224863, 0.125846)) < 1e-5),
        ("Oklab of pure blue", math.dist(oklab(linear((0, 0, 255))), (0.452014, -0.032457, -0.311528)) < 1e-5),
        ("a gray stays the same gray in every simulation",
         all(math.dist(seen((120, 120, 120), view), linear((120, 120, 120))) < 1e-5 for view, _ in VIEWS)),
        ("pure red and pure green come close with protanopia, not with full color vision",
         difference((255, 0, 0), (0, 150, 0), "protan") < 20 < difference((255, 0, 0), (0, 150, 0))),
        ("CIE lightness of white is 100 and of black 0",
         abs(lightness((255, 255, 255)) - 100) < 1e-9 and lightness((0, 0, 0)) == 0),
        ("a mix reds!40 is 40 percent of the color on white",
         parse_color("red!40", {}) == (255.0, 153.0, 153.0)),
        ("a web code and three numbers name the same color",
         parse_color("#c81e1e", {}) == (200, 30, 30) == tuple(int(v) for v in parse_color("200,30,30", {}))),
        ("steps of one hue are recognized", is_one_hue([(0, 48, 100), (0, 77, 152), (4, 107, 208)])),
        ("grays are recognized as steps of one color", is_one_hue([(0, 0, 0), (93, 93, 93), (142, 142, 142)])),
        ("blue and orange are not one hue", not is_one_hue([(0, 77, 152), (200, 122, 10)])),
        ("three numbers in a row are read as one color",
         rejoined(["200", "30", "30", "teal", "12", "300", "7"]) == ["200,30,30", "teal", "12", "300", "7"]),
    ]
    failed = [name for name, good in checks if not good]
    for name, good in checks:
        print(f"  {'PASS' if good else 'FAIL'}   {name}")
    print()
    print(f"{len(checks) - len(failed)} of {len(checks)} checks of the measures hold")
    return 1 if failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Measure which colors a chart or a diagram can use: contrast with the page, and whether "
                    "the colors of a set can be told apart.",
        epilog="The first lines of this file explain the measures and the limits.")
    parser.add_argument("colors", nargs="*", metavar="COLOR",
                        help="a style name, or colors as 200,30,30 or \"#c81e1e\" or a name; "
                             "with none, every style of the setup file")
    parser.add_argument("--setup", default=None, metavar="FILE",
                        help=f"the LaTeX file that defines the colors (default: {SETUP} beside the folder tools)")
    parser.add_argument("--on", default="white", metavar="COLOR", help="the background (default: white)")
    parser.add_argument("--pairs", action="store_true", help="print the numbers of every pair of a set")
    parser.add_argument("--selftest", action="store_true", help="check the measures against known values")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    args.colors = rejoined(args.colors)
    try:
        setup = Path(args.setup) if args.setup else ROOT / SETUP
        known, unread = read_setup(setup) if setup.is_file() else ({}, [])
        if args.setup and not setup.is_file():
            raise Problem(f"there is no file {setup}")
        background = parse_color(args.on, known)
        rep = Report()
        page = "the white page" if min(background) >= 254.5 else f"the background {args.on}"
        styles = styles_of(known)

        def style(name):
            colors = [known[name + digit][0] for digit in "1234"]
            labels = [name + digit for digit in "1234"]
            rep.title(f"Style {name}")
            for digit, rgb in zip("1234", colors):
                judge_color(rep, name + digit, rgb, background, known[name + digit][2])
            judge_set(rep, colors, labels, "as a set", args.pairs)

        if not args.colors:
            if not known:
                raise Problem(f"there is no file {setup}: name colors to measure, or the file with --setup")
            print(f"Colors of {setup.name} against {page}")
            single = [name for name in known if not any(name[:-1] == s and name[-1] in "1234" for s in styles)]
            if single:
                rep.title("Single colors")
                for name in single:
                    judge_color(rep, name, known[name][0], background, known[name][2], may_be_fill=True)
            for name in styles:
                style(name)
            families = [name for name in styles if is_one_hue([known[name + digit][0] for digit in "1234"])]
            if len(families) > 1:
                judge_families(rep, known, families)
            for name, model, number in unread:
                rep.line("NOTE", f"{name} (line {number}) is defined in the color model {model}, which this "
                                 "script does not read: define it with RGB to have it measured.")
        elif len(args.colors) == 1 and args.colors[0] in styles:
            name = args.colors[0]
            print(f"Colors against {page}")
            style(name)
            if name in LATEX_NAMES and name not in known:
                rep.title(f"The color that LaTeX calls {name} (it is not one of the four above)")
                judge_color(rep, name, parse_color(name, known), background)
        else:
            given = []
            for text in args.colors:
                if text in styles and text not in known and text not in LATEX_NAMES:
                    given.extend((text + digit, known[text + digit][0]) for digit in "1234")
                else:
                    given.append((text, parse_color(text, known)))
            print(f"Colors against {page}")
            rep.title("Each color")
            for label, rgb in given:
                judge_color(rep, label, rgb, background)
            if len(given) > 1:
                rep.title("As a set, side by side in one figure")
                judge_set(rep, [rgb for _, rgb in given], [label for label, _ in given], "the set", True)
    except Problem as problem:
        print(f"check_colors: {problem}", file=sys.stderr)
        return 2
    print()
    counts = rep.counts
    print(f"{counts['PASS']} passed, {counts['FAIL']} failed, {counts['NOTE']} note{'s' if counts['NOTE'] != 1 else ''}")
    if counts["FAIL"]:
        print("A color that fails can still be a fill with a dark outline and a label; two colors that look "
              "alike need another hue or another lightness. README.md, \"Which colors can be used\", has the list.")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())

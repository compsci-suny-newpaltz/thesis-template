#!/usr/bin/env python3
"""Check that this computer has what the thesis needs to build.

    python3 tools/check_setup.py        macOS and Linux
    py tools\\check_setup.py             Windows

Run it after you installed LaTeX as INSTALL.md describes, and again when a
build fails. It needs Python 3.8 or later and nothing else.

The script
  - looks for the programs of the build (lualatex, latexmk, bibtex),
  - reads the release of LaTeX, which has to be 2025-11-01 or later,
  - looks for every LaTeX package and font the template loads,
  - builds the preamble of your thesis.tex with one line of text in a
    temporary folder, which proves that the installation can build it,
  - says which of Times New Roman, Arial and Calibri LuaLaTeX finds here,
  - looks for the Python packages of tools/check_thesis.py.

Each line of the report starts with one of three words:

    PASS   in place
    FAIL   missing or too old; the line says how to fix it, and the script
           ends with exit code 1
    NOTE   worth knowing, and nothing that stops a build
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WINDOWS = os.name == "nt"
MAC = sys.platform == "darwin"
NEEDED_RELEASE = (2025, 11, 1)
GUIDE = "INSTALL.md"

# A file that LaTeX loads, and the TeX Live package that holds it. The list
# was made from the files that a build of the template reads (thesis.fls),
# for all three values of \thesisfont.
PACKAGES = [
    ("report.cls", "latex"),
    ("documentmetadata-support.ltx", "latex-lab"),
    ("tagpdf.sty", "tagpdf"),
    ("pdfmanagement-testphase.sty", "pdfmanagement"),
    ("luamml.sty", "luamml"),
    ("luaotfload.sty", "luaotfload"),
    ("fontspec.sty", "fontspec"),
    ("unicode-math.sty", "unicode-math"),
    ("lualatex-math.sty", "lualatex-math"),
    ("amsmath.sty", "amsmath"),
    ("amsthm.sty", "amscls"),
    ("geometry.sty", "geometry"),
    ("setspace.sty", "setspace"),
    ("graphicx.sty", "graphics"),
    ("xcolor.sty", "xcolor"),
    ("booktabs.sty", "booktabs"),
    ("longtable.sty", "tools"),
    ("xurl.sty", "xurl"),
    ("tikz.sty", "pgf"),
    ("pgfplots.sty", "pgfplots"),
    ("algpseudocode.sty", "algorithmicx"),
    ("placeins.sty", "placeins"),
    ("tocbibind.sty", "tocbibind"),
    ("natbib.sty", "natbib"),
    ("plainnat.bst", "natbib"),
    ("hyperref.sty", "hyperref"),
    ("bookmark.sty", "bookmark"),
    ("cleveref.sty", "cleveref"),
    # Fonts that come with TeX: the stand-ins for the three typefaces, the
    # fonts of the formulas, and the font of code.
    ("texgyretermes-regular.otf", "tex-gyre"),
    ("texgyretermes-math.otf", "tex-gyre-math"),
    ("Arimo-Regular.ttf", "arimo"),
    ("Carlito-Regular.ttf", "carlito"),
    ("LeteSansMath.otf", "lete-sans-math"),
    ("lmmono10-regular.otf", "lm"),
]

# The name by which the template asks for a font, and its package.
FONT_PACKAGES = {
    "tex gyre termes": "tex-gyre",
    "tex gyre termes math": "tex-gyre-math",
    "tex gyre heros": "tex-gyre",
    "arimo": "arimo",
    "carlito": "carlito",
    "lete sans math": "lete-sans-math",
    "fira math": "firamath",
    "latin modern mono": "lm",
    "latin modern math": "lm-math",
}

# TeX Live as Debian and Ubuntu package it: the packages that hold every file
# of PACKAGES, the programs and the fonts (INSTALL.md has the same line).
DEBIAN_PACKAGES = ("texlive-luatex texlive-latex-extra texlive-fonts-extra texlive-science texlive-pictures "
                   "latexmk tex-gyre")

TYPEFACES = [
    # choice in thesis.tex, the typeface the Library names, its stand-in
    ("times", "Times New Roman", "TeX Gyre Termes"),
    ("arial", "Arial", "Arimo"),
    ("calibri", "Calibri", "Carlito"),
]


# --------------------------------------------------------------------------
# The report
# --------------------------------------------------------------------------
class Report:
    def __init__(self):
        self.fails = 0
        self.notes = 0

    def section(self, title):
        print()
        print(title.upper())
        sys.stdout.flush()

    def line(self, status, text, details=()):
        print(f"  {status}  {text}")
        for d in details:
            print(f"          {d}")
        sys.stdout.flush()

    def passed(self, text, details=()):
        self.line("PASS", text, details)

    def failed(self, text, details=()):
        self.fails += 1
        self.line("FAIL", text, details)

    def note(self, text, details=()):
        self.notes += 1
        self.line("NOTE", text, details)


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def run(cmd, cwd=None, timeout=120, env=None):
    """Run a program. Returns (exit code or None when it could not run, output)."""
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout)
        return p.returncode, p.stdout.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired as error:
        out = error.stdout.decode("utf-8", errors="replace") if error.stdout else ""
        return None, out + f"\n(stopped after {timeout} seconds)"
    except OSError as error:
        return None, str(error)


def unwrap(text):
    """TeX breaks the lines of its log after 79 characters. Join them again."""
    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        while len(lines[i]) == 79 and i + 1 < len(lines):
            i += 1
            line += lines[i]
        out.append(line)
        i += 1
    return "\n".join(out)


def release_in(text):
    m = re.search(r"LaTeX2e <(\d{4})-(\d\d)-(\d\d)>", text)
    return tuple(int(x) for x in m.groups()) if m else None


def date(release):
    return "%04d-%02d-%02d" % release


def tex_folders_off_the_path():
    """Folders in the usual places that hold lualatex."""
    name = "lualatex.exe" if WINDOWS else "lualatex"
    patterns = []
    if WINDOWS:
        drive = os.environ.get("SystemDrive", "C:")
        patterns += [drive + r"\texlive\*\bin\windows",
                     os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Programs\MiKTeX\miktex\bin\x64"),
                     os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), r"MiKTeX\miktex\bin\x64")]
    else:
        if MAC:
            patterns.append("/Library/TeX/texbin")
        patterns += ["/usr/local/texlive/*/bin/*", os.path.expanduser("~/texlive/*/bin/*"),
                     "/opt/texlive/*/bin/*"]
    found = []
    for pattern in patterns:
        for folder in sorted(glob.glob(pattern), reverse=True):
            if os.path.isfile(os.path.join(folder, name)) and folder not in found:
                found.append(folder)
    return found


class Tex:
    """What is known about the TeX installation."""
    lualatex = None
    banner = ""          # first line of lualatex --version
    miktex = False
    year = None          # of TeX Live
    vendor = ""          # "Debian", "Arch Linux", ...: TeX Live as packaged by someone else
    texmfdist = ""
    release = None       # (2026, 11, 1)
    missing = ()         # (file, package) for each file of PACKAGES that is not installed
    not_looked = ""      # why the list of packages was not checked
    programs = None      # packages of the programs that were not found

    def __init__(self):
        self.programs = []

    def name(self):
        if self.miktex:
            return "MiKTeX"
        if self.year:
            return f"TeX Live {self.year}" + (f" as packaged by {self.vendor}" if self.vendor else "")
        return "this TeX installation"

    def own_tlmgr(self):
        """True when tlmgr of TeX Live itself can add packages."""
        return bool(self.year) and not self.vendor and not self.miktex and shutil.which("tlmgr") is not None

    def tlmgr(self, arguments):
        """The tlmgr command line for this computer."""
        tlmgr = "tlmgr"
        if not WINDOWS and self.texmfdist and not os.access(self.texmfdist, os.W_OK):
            # TeX Live belongs to the administrator. On Linux, sudo does not
            # search the PATH of the user, so the full path is given.
            tlmgr = "sudo tlmgr" if MAC else "sudo " + (shutil.which("tlmgr") or "tlmgr")
        return f"{tlmgr} {arguments}"

    def how_to_update(self):
        if self.miktex:
            return "Open MiKTeX Console, choose Updates, and install all updates. Or run:  miktex packages update"
        if self.vendor:
            return (f"{self.name()} is older than the template needs. Install TeX Live from TUG "
                    f"as {GUIDE} describes; it can stand beside the packaged one.")
        if self.year and self.year >= 2025 and shutil.which("tlmgr"):
            return "Update TeX Live:  " + self.tlmgr("update --self --all")
        return f"Install the current TeX Live as {GUIDE} describes."

    def how_to_repair(self):
        """What to do when LuaLaTeX is there and cannot build anything."""
        if self.vendor == "Debian":
            return ["The TeX Live of Debian and Ubuntu comes in many packages, and some of them are missing here.",
                    "Install with:  sudo apt install " + DEBIAN_PACKAGES]
        return [f"The installation is incomplete or damaged. Install TeX Live again as {GUIDE} describes."]

    def how_to_add(self, packages):
        """The lines that say how to install packages on this computer."""
        packages = " ".join(sorted(set(packages)))
        if self.miktex:
            return [f"Install with:  miktex packages install {packages}",
                    "MiKTeX Console does the same under Packages."]
        if self.own_tlmgr():
            return ["Install with:  " + self.tlmgr("install " + packages),
                    "If tlmgr answers that it has to be updated first:  " + self.tlmgr("update --self")]
        if self.vendor == "Debian":
            return ["Install with:  sudo apt install " + DEBIAN_PACKAGES,
                    "Those packages of Debian and Ubuntu hold everything the template loads."]
        return [f"Install with the package manager that installed {self.name()} (its full TeX Live package "
                f"holds everything), or install TeX Live from TUG as {GUIDE} describes. "
                f"The name in TeX Live:  {packages}"]


# --------------------------------------------------------------------------
# The checks
# --------------------------------------------------------------------------
def look_for_packages(tex):
    """Ask kpsewhich for every file of PACKAGES. Sets tex.missing, or tex.not_looked with the reason."""
    if tex.miktex:
        tex.not_looked = ("MiKTeX installs a missing package by itself when a build asks for it, so the list is not "
                          "checked here. Allow the installation when MiKTeX asks; the test build below shows the result")
        return
    kpsewhich = shutil.which("kpsewhich")
    if not kpsewhich:
        tex.not_looked = ("kpsewhich was not found, so the list of packages is not checked. The test build below "
                          "shows whether one is missing")
        return
    code, out = run([kpsewhich, "-var-value", "TEXMFDIST"])
    if code == 0 and out.strip():
        tex.texmfdist = out.strip().splitlines()[-1]
    code, out = run([kpsewhich] + [name for name, _ in PACKAGES], timeout=300)
    if code is None:
        tex.not_looked = "kpsewhich did not run, so the list of packages is not checked: " + out.strip()[:200]
        return
    found = {os.path.basename(line.strip()).lower() for line in out.splitlines() if line.strip()}
    tex.missing = [(name, package) for name, package in PACKAGES if name.lower() not in found]


TRIVIAL = "\\documentclass{article}\n\\begin{document}\nSetup check.\n\\end{document}\n"


def check_release(rep, tex, work):
    """Build a trivial document: LuaLaTeX works at all, and the log names the release of LaTeX."""
    (work / "trivial.tex").write_text(TRIVIAL, encoding="utf-8")
    code, out = run([tex.lualatex, "-interaction=nonstopmode", "-halt-on-error", "trivial.tex"], cwd=work, timeout=600)
    tex.release = release_in(out)
    if code != 0 or not (work / "trivial.pdf").is_file():
        lines = [line for line in unwrap(out).splitlines() if line.startswith("!") or "rror" in line][:4]
        rep.failed("LuaLaTeX cannot build even a document of one line", lines + tex.how_to_repair())
        return False
    if not tex.release:
        rep.note("The release of LaTeX could not be read from the log")
        return True
    if tex.release < NEEDED_RELEASE:
        rep.failed(f"LaTeX {date(tex.release)} is too old: the template needs LaTeX {date(NEEDED_RELEASE)} or later",
                   [tex.how_to_update()])
        return False
    rep.passed(f"LaTeX {date(tex.release)} (the template needs {date(NEEDED_RELEASE)} or later)")
    return True


def check_programs(rep, tex, work):
    """LuaLaTeX, the release of LaTeX, latexmk and BibTeX. Returns False when nothing further can be checked."""
    rep.section("Programs")
    tex.lualatex = shutil.which("lualatex")
    if not tex.lualatex:
        folders = tex_folders_off_the_path()
        if folders:
            rep.failed(f"LuaLaTeX is installed in {folders[0]}, and the terminal does not find it there",
                       ["Close this terminal and open a new one: a terminal that was open during the installation "
                        "does not know the new programs.",
                        f"If that does not help, add the folder to the PATH. {GUIDE} says how."])
        else:
            rep.failed("LuaLaTeX was not found: LaTeX is not installed, or its folder is not on the PATH",
                       [f"Install TeX Live as {GUIDE} describes. After the installation, open a new terminal."])
        return False
    code, out = run([tex.lualatex, "--version"], timeout=120)
    lines = out.strip().splitlines() or [""]
    # MiKTeX can print a remark of its own before the line that names the program.
    tex.banner = next((line for line in lines if line.startswith("This is ")), lines[0])
    if code != 0:
        rep.failed(f"LuaLaTeX is at {tex.lualatex} and does not start", [tex.banner[:200]])
        return False
    tex.miktex = "miktex" in out.lower()
    m = re.search(r"TeX Live (\d{4})(?:/([^)]+))?", out)
    if m and not tex.miktex:
        tex.year = int(m.group(1))
        tex.vendor = (m.group(2) or "").strip()
    rep.passed(f"LuaLaTeX: {tex.banner.replace('This is ', '')}", [tex.lualatex])
    if not check_release(rep, tex, work):
        return False
    look_for_packages(tex)

    # A program that is missing is installed by the same command as the
    # missing packages, so that there is one command to copy.
    below = ["The command under \"LaTeX packages and fonts\" below installs it with the other missing packages."]
    by_hand = f"Without latexmk, build with the five commands in {GUIDE}, under \"Without latexmk\"."
    latexmk = shutil.which("latexmk")
    code, out = run([latexmk, "-v"]) if latexmk else (None, "")
    if latexmk and code == 0:
        m = re.search(r"Version\s+(\S+)", out)
        rep.passed("latexmk" + (f" {m.group(1)}" if m else ""))
    elif latexmk:
        details = out.strip().splitlines()[:3]
        if tex.miktex or "perl" in out.lower():
            details.append("latexmk is a Perl script, and MiKTeX has no Perl of its own. Install Strawberry Perl "
                           "(strawberryperl.com), open a new terminal, and run this check again.")
        rep.failed("latexmk is installed and does not run", details + [by_hand])
    else:
        tex.programs.append("latexmk")
        rep.failed("latexmk was not found", (below if tex.missing else tex.how_to_add(["latexmk"])) + [by_hand])
    if shutil.which("bibtex"):
        rep.passed("bibtex")
    else:
        tex.programs.append("bibtex")
        rep.failed("bibtex was not found", below if tex.missing else tex.how_to_add(["bibtex"]))
    return True


def check_packages(rep, tex):
    rep.section("LaTeX packages and fonts of the template")
    if tex.not_looked:
        rep.note(tex.not_looked)
        return True
    if not tex.missing:
        rep.passed(f"All {len(PACKAGES)} files that were looked for are installed "
                   f"({len(set(p for _, p in PACKAGES))} packages)")
        return True
    packages = sorted(set(package for _, package in tex.missing))
    rep.failed(f"{len(packages)} of the packages are not installed: " + " ".join(packages),
               tex.how_to_add(packages + tex.programs)
               + ["Files that were not found: " + ", ".join(name for name, _ in tex.missing)])
    return False


PROBE = r"""
% --- added by tools/check_setup.py ---
\providecommand{\thesisfont}{?}
\providecommand{\thesisheadings}{?}
\typeout{SETUPCHECK choice: \thesisfont}
\typeout{SETUPCHECK headings: \thesisheadings}
\ifdefined\IfFontExistsTF
  \newcommand{\SetupCheckFont}[1]{\IfFontExistsTF{#1}%
    {\typeout{SETUPCHECK font yes: #1}}{\typeout{SETUPCHECK font no: #1}}}
  \SetupCheckFont{Times New Roman}\SetupCheckFont{Arial}\SetupCheckFont{Calibri}
\fi
\begin{document}
One line of text and a formula, $a^2 + b^2 = c^2$.
\end{document}
"""


def explain_failure(log, tex):
    """Turn the first error of a LaTeX log into advice. Returns the lines to print."""
    m = re.search(r"File [`']([^']+)' not found", log)
    if m:
        name = m.group(1)
        package = dict(PACKAGES).get(name)
        if package:
            return [f"The file {name} is missing."] + tex.how_to_add([package])
        advice = [f"The file {name} is missing: the LaTeX package that holds it is not installed."]
        if tex.own_tlmgr():
            advice.append("Find its package with:  tlmgr search --global --file /" + name)
            advice.append("Then install it with:  " + tex.tlmgr("install") + " <package>")
        return advice
    m = re.search(r'The font "([^"]+)" cannot be found', log)
    if m:
        name = m.group(1)
        package = FONT_PACKAGES.get(name.lower())
        if package:
            return [f"The font {name} is missing."] + tex.how_to_add([package])
        return [f"The font {name} is missing. If thesis-setup.tex asks for a font of your own choice, install "
                "that font for all users of the computer, or put back one of the three choices in thesis.tex."]
    if "This template needs LaTeX" in log or re.search(r"Undefined control sequence[^\n]*\n[^\n]*\\DocumentMetadata", log):
        return ["LaTeX is too old for the template.", tex.how_to_update()]
    lines = [line for line in log.splitlines() if line.startswith("!") or re.match(r"^\S+:\d+: ", line)]
    return ["The first error in the log:"] + (lines[:2] or ["(no line that starts with ! was found)"])


def check_build(rep, tex, work):
    """Build the preamble of thesis.tex with a body of one line."""
    rep.section("Test build")
    source = ROOT / "thesis.tex"
    try:
        text = source.read_text(encoding="utf-8", errors="replace")
    except OSError:
        rep.failed(f"{source} cannot be read. Run this script from a copy of the template: "
                   "python3 tools/check_setup.py")
        return None
    i = text.find("\\begin{document}")
    if i < 0:
        rep.failed(f"{source} has no \\begin{{document}}")
        return None
    for other in ROOT.glob("*.tex"):
        if other.name != "thesis.tex":
            shutil.copy(str(other), str(work / other.name))
    (work / "setupcheck.tex").write_text(text[:i] + PROBE, encoding="utf-8")
    print("  Building the first lines of thesis.tex with one line of text. The first LuaLaTeX run on a")
    print("  new installation indexes the fonts of the computer and can take some minutes ...")
    sys.stdout.flush()
    env = dict(os.environ, max_print_line="1000")
    start = time.time()
    code, out = run([tex.lualatex, "-interaction=nonstopmode", "-halt-on-error", "-file-line-error", "setupcheck.tex"],
                    cwd=work, timeout=1800, env=env)
    seconds = time.time() - start
    try:
        log = (work / "setupcheck.log").read_text(encoding="utf-8", errors="replace")
    except OSError:
        log = out
    log = unwrap(log)
    facts = dict(choice=None, headings=None, fonts={})
    for m in re.finditer(r"^SETUPCHECK (choice|headings): (.*)$", log, re.M):
        facts[m.group(1)] = m.group(2).strip()
    for m in re.finditer(r"^SETUPCHECK font (yes|no): (.*)$", log, re.M):
        facts["fonts"][m.group(2).strip()] = m.group(1) == "yes"
    pdf = work / "setupcheck.pdf"
    if code is None and "stopped after" in out:
        rep.failed("The test build did not end within 30 minutes",
                   ["If MiKTeX asked for permission to install packages in a window, answer it and run this check again."])
        return None
    if code != 0 or not pdf.is_file() or pdf.stat().st_size == 0:
        rep.failed("LuaLaTeX cannot build the preamble of thesis.tex",
                   explain_failure(log, tex) + [f"The whole log: {work / 'setupcheck.log'}"])
        return None
    if re.search(r"^LaTeX template Warning", log, re.M):
        rep.failed("The heading settings of thesis-setup.tex do not fit this release of LaTeX",
                   ["Set \\thesisheadings to plain in thesis.tex, or build with TeX Live 2026 (see the README, "
                    "\"When something goes wrong\")."])
    else:
        rep.passed(f"LuaLaTeX built the preamble of thesis.tex with tagging and one page of text ({seconds:.0f} s)")
    return facts


def check_typefaces(rep, facts):
    rep.section("Typefaces")
    fonts = facts["fonts"]
    if not fonts:
        rep.note("Which typefaces LuaLaTeX finds could not be read from the test build")
        return
    choice = facts["choice"]
    for key, real, standin in TYPEFACES:
        chosen = " This is the choice in thesis.tex." if key == choice else ""
        if fonts.get(real):
            rep.passed(f"{real} is installed: \\thesisfont{{{key}}} sets the text in it.{chosen}")
        elif key == choice:
            rep.note(f"{real} is not installed, so the PDF uses {standin}, a free stand-in. That is fine while you "
                     f"write. Build the copy you hand in on a computer that has {real}, or install it here. "
                     "This is the choice in thesis.tex.")
        else:
            rep.note(f"{real} is not installed: \\thesisfont{{{key}}} would use {standin}, a free stand-in")
    if choice and choice not in [key for key, _, _ in TYPEFACES]:
        rep.note(f"\\thesisfont is set to {choice}, which is none of times, arial, calibri")


PYTHON_PROBE = (
    "import sys\n"
    "try:\n"
    "    import pymupdf\n"
    "except ImportError:\n"
    "    import fitz as pymupdf\n"
    "import pikepdf\n"
    "print('Python %d.%d.%d' % sys.version_info[:3], 'with PyMuPDF',\n"
    "      getattr(pymupdf, '__version__', None) or getattr(pymupdf, 'VersionBind', ''),\n"
    "      'and pikepdf', pikepdf.__version__)\n"
)


def packages_of(python):
    """What the probe prints for this Python, or nothing when one of the two packages is missing."""
    code, out = run([python, "-c", PYTHON_PROBE], timeout=300)
    if code != 0:
        return ""
    return next((line.strip() for line in reversed(out.splitlines()) if line.startswith("Python ")), "")


def this_python():
    """How to start the Python that runs this script from a terminal."""
    short = "py" if WINDOWS else "python3"
    if WINDOWS and shutil.which("py"):
        return short
    found = shutil.which(short)
    if found and os.path.realpath(found) == os.path.realpath(sys.executable):
        return short
    return f'"{sys.executable}"' if " " in sys.executable else sys.executable


def check_python(rep):
    """The two Python packages of tools/check_thesis.py: in the folder .venv of the thesis, or in this Python."""
    rep.section("Checker of the finished PDF")
    tools = "tools\\" if WINDOWS else "tools/"
    in_venv = ".venv\\Scripts\\python" if WINDOWS else ".venv/bin/python"
    venv = ROOT / ".venv"
    venv_python = venv / ("Scripts/python.exe" if WINDOWS else "bin/python")
    has_venv = venv_python.is_file()
    this_is_the_venv = Path(sys.prefix).resolve() == venv.resolve()
    # The guide installs the packages into .venv, and this script is usually
    # started with the Python of the system. So .venv is asked first.
    if has_venv:
        found = packages_of(str(venv_python))
        if found:
            rep.passed(f"The folder .venv holds {found}",
                       [f"Run the checker with:  {in_venv} {tools}check_thesis.py thesis.pdf"])
            return True
    if not (has_venv and this_is_the_venv):
        found = packages_of(sys.executable)
        if found:
            rep.passed(found, [f"Run the checker with:  {this_python()} {tools}check_thesis.py thesis.pdf"])
            return True
    why = ["The thesis builds without them. They are needed only to check the finished PDF."]
    if has_venv:
        rep.note("The folder .venv is there, and PyMuPDF or pikepdf is missing in it",
                 why + [f"Install them with:  {in_venv} -m pip install -r {tools}requirements.txt"])
        return False
    version = "%d.%d.%d" % sys.version_info[:3]
    first = "py -m venv .venv" if WINDOWS else "python3 -m venv .venv"
    rep.note(f"PyMuPDF and pikepdf are not installed for Python {version}",
             why + [f"In the folder of the thesis:  {first}",
                    f"                              {in_venv} -m pip install -r {tools}requirements.txt",
                    f"Then run the checker with:    {in_venv} {tools}check_thesis.py thesis.pdf"])
    return False


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if len(sys.argv) > 1:
        print(__doc__.strip())
        return 0 if sys.argv[1] in ("-h", "--help") else 2
    print(f"Setup check for the thesis template in {ROOT}")
    rep = Report()
    tex = Tex()
    can_build = False
    work = Path(tempfile.mkdtemp(prefix="thesis-setup-check-"))
    keep = False
    try:
        if check_programs(rep, tex, work):
            if check_packages(rep, tex):
                facts = check_build(rep, tex, work)
                if facts is None:
                    keep = True
                else:
                    can_build = rep.fails == 0
                    check_typefaces(rep, facts)
        checker = check_python(rep)
    finally:
        if not keep:
            shutil.rmtree(str(work), ignore_errors=True)
    print()
    if rep.fails == 0 and can_build:
        print("RESULT  This computer can build the thesis. In the folder of the thesis:  latexmk")
        if not checker:
            print("        The checker of the finished PDF is not set up yet: see the NOTE above.")
        return 0
    print(f"RESULT  {rep.fails} point{'s' if rep.fails != 1 else ''} to fix before the thesis builds here: "
          "see the FAIL lines above, then run this check again.")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit("\nStopped.")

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
    ("FiraMath-Regular.otf", "firamath"),
    ("lmmono10-regular.otf", "lm"),
]

# The name by which the template asks for a font, and its package.
FONT_PACKAGES = {
    "tex gyre termes": "tex-gyre",
    "tex gyre termes math": "tex-gyre-math",
    "tex gyre heros": "tex-gyre",
    "arimo": "arimo",
    "carlito": "carlito",
    "fira math": "firamath",
    "latin modern mono": "lm",
    "latin modern math": "lm-math",
}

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
            return "Open MiKTeX Console, choose Updates, and install all updates."
        if self.vendor:
            return (f"{self.name()} is older than the template needs. Install TeX Live from TUG "
                    f"as {GUIDE} describes; it can stand beside the packaged one.")
        if self.year and self.year >= 2025 and shutil.which("tlmgr"):
            return "Update TeX Live:  " + self.tlmgr("update --self --all")
        return f"Install the current TeX Live as {GUIDE} describes."

    def how_to_add(self, packages):
        """The lines that say how to install packages on this computer."""
        packages = " ".join(sorted(set(packages)))
        if self.miktex:
            return [f"Install in MiKTeX Console, under Packages:  {packages}"]
        if self.own_tlmgr():
            return ["Install with:  " + self.tlmgr("install " + packages),
                    "If tlmgr answers that it has to be updated first:  " + self.tlmgr("update --self")]
        return [f"Install with the package manager that installed {self.name()} (its full TeX Live package "
                f"holds everything), or install TeX Live from TUG as {GUIDE} describes. "
                f"The name in TeX Live:  {packages}"]


# --------------------------------------------------------------------------
# The checks
# --------------------------------------------------------------------------
def check_programs(rep, tex):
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
    tex.banner = (out.strip().splitlines() or [""])[0]
    if code != 0:
        rep.failed(f"LuaLaTeX is at {tex.lualatex} and does not start", [tex.banner[:200]])
        return False
    tex.miktex = "miktex" in out.lower()
    m = re.search(r"TeX Live (\d{4})(?:/([^)]+))?", out)
    if m and not tex.miktex:
        tex.year = int(m.group(1))
        tex.vendor = (m.group(2) or "").strip()
    rep.passed(f"LuaLaTeX: {tex.banner.replace('This is ', '')}", [tex.lualatex])
    kpsewhich = shutil.which("kpsewhich")
    if kpsewhich and not tex.miktex:
        code, out = run([kpsewhich, "-var-value", "TEXMFDIST"])
        if code == 0:
            tex.texmfdist = out.strip().splitlines()[-1] if out.strip() else ""

    latexmk = shutil.which("latexmk")
    code, out = run([latexmk, "-v"]) if latexmk else (None, "")
    if latexmk and code == 0:
        m = re.search(r"Version\s+(\S+)", out)
        rep.passed("latexmk" + (f" {m.group(1)}" if m else ""))
    elif latexmk:
        details = [line for line in out.strip().splitlines()[:3]]
        if tex.miktex or "perl" in out.lower():
            details.append("latexmk is a Perl script, and MiKTeX has no Perl of its own. Install Strawberry Perl "
                           "(strawberryperl.com), open a new terminal, and run this check again.")
        details.append(f"Without latexmk, build with the five commands in {GUIDE}, under \"Without latexmk\".")
        rep.failed("latexmk is installed and does not run", details)
    else:
        rep.failed("latexmk was not found", tex.how_to_add(["latexmk"])
                   + [f"Without latexmk, build with the five commands in {GUIDE}, under \"Without latexmk\"."])
    if shutil.which("bibtex"):
        rep.passed("bibtex")
    else:
        rep.failed("bibtex was not found", tex.how_to_add(["bibtex"]))
    return True


TRIVIAL = "\\documentclass{article}\n\\begin{document}\nSetup check.\n\\end{document}\n"


def check_release(rep, tex, work):
    """Build a trivial document: LuaLaTeX works at all, and the log names the release of LaTeX."""
    (work / "trivial.tex").write_text(TRIVIAL, encoding="utf-8")
    code, out = run([tex.lualatex, "-interaction=nonstopmode", "-halt-on-error", "trivial.tex"], cwd=work, timeout=600)
    tex.release = release_in(out)
    if code != 0 or not (work / "trivial.pdf").is_file():
        lines = [line for line in unwrap(out).splitlines() if line.startswith("!") or "rror" in line][:4]
        rep.failed("LuaLaTeX cannot build even a document of one line",
                   lines + [f"The installation is incomplete or damaged. Install TeX Live again as {GUIDE} describes."])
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


def check_packages(rep, tex):
    rep.section("LaTeX packages and fonts of the template")
    if tex.miktex:
        rep.note("MiKTeX installs a missing package by itself when a build asks for it, so the list is not "
                 "checked here. Allow the installation when MiKTeX asks; the test build below shows the result")
        return True
    kpsewhich = shutil.which("kpsewhich")
    if not kpsewhich:
        rep.note("kpsewhich was not found, so the list of packages is not checked. The test build below shows "
                 "whether one is missing")
        return True
    names = [name for name, _ in PACKAGES]
    code, out = run([kpsewhich] + names, timeout=300)
    if code is None:
        rep.note("kpsewhich did not run, so the list of packages is not checked", [out.strip()[:200]])
        return True
    found = {os.path.basename(line.strip()).lower() for line in out.splitlines() if line.strip()}
    missing = [(name, package) for name, package in PACKAGES if name.lower() not in found]
    if not missing:
        rep.passed(f"All {len(names)} files that were looked for are installed "
                   f"({len(set(p for _, p in PACKAGES))} packages)")
        return True
    packages = sorted(set(package for _, package in missing))
    rep.failed(f"{len(packages)} of the packages are not installed: " + " ".join(packages),
               tex.how_to_add(packages)
               + ["Files that were not found: " + ", ".join(name for name, _ in missing)])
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


def check_python(rep):
    rep.section("Checker of the finished PDF")
    version = "%d.%d.%d" % sys.version_info[:3]
    found, missing = [], []
    try:
        try:
            import pymupdf
        except ImportError:
            import fitz as pymupdf
        found.append("PyMuPDF " + getattr(pymupdf, "__version__", getattr(pymupdf, "VersionBind", "")))
    except ImportError:
        missing.append("PyMuPDF")
    try:
        import pikepdf
        found.append("pikepdf " + getattr(pikepdf, "__version__", ""))
    except ImportError:
        missing.append("pikepdf")
    if not missing:
        rep.passed(f"Python {version} with {' and '.join(found)}")
        return True
    python = ".venv\\Scripts\\python" if WINDOWS else ".venv/bin/python"
    first = "py -m venv .venv" if WINDOWS else "python3 -m venv .venv"
    requirements = "tools\\requirements.txt" if WINDOWS else "tools/requirements.txt"
    details = ["The thesis builds without them. They are needed only to check the finished PDF.",
               f"In the folder of the thesis:  {first}",
               f"                              {python} -m pip install -r {requirements}",
               f"Then run the checker with:    {python} " + ("tools\\check_thesis.py" if WINDOWS else "tools/check_thesis.py")
               + " thesis.pdf"]
    venv = ROOT / ".venv"
    if venv.is_dir() and Path(sys.prefix).resolve() != venv.resolve():
        details = [f"The folder .venv is there, and this script was started with another Python. Start it with:  "
                   f"{python} " + ("tools\\check_setup.py" if WINDOWS else "tools/check_setup.py")]
    rep.note(f"Python {version} is missing {' and '.join(missing)}", details)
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
        if check_programs(rep, tex) and check_release(rep, tex, work):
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
            print("        The checker of the finished PDF cannot run yet: see the NOTE above.")
        return 0
    print(f"RESULT  {rep.fails} point{'s' if rep.fails != 1 else ''} to fix before the thesis builds here: "
          "see the FAIL lines above, then run this check again.")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit("\nStopped.")

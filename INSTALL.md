# Installing LaTeX and building the thesis

This page takes a computer without LaTeX to a finished `thesis.pdf`, on macOS, Windows and Linux. It has four steps: install LaTeX, check the installation, build the PDF, and set up the checker of the finished PDF. The steps are the same for the full template and for the one-file version, which differ only in the build command. The last section lists what was run on real machines and what was not.

You can also skip the installation. Every push to GitHub builds and checks the PDF there, and Overleaf builds it in the browser; the README describes both.

## What the build needs

| What | Why | Where it comes from |
| --- | --- | --- |
| TeX Live 2026 | It holds LuaLaTeX, the program that builds the PDF, and every package and font the template loads. | MacTeX on a Mac, the TeX Live installer on Windows and Linux |
| `latexmk` | It runs LuaLaTeX and BibTeX as often as the cross-references need. | Part of TeX Live |
| Python 3.9 or later | Only for the scripts in `tools/`, which check the installation and the finished PDF. The PDF builds without it. | Apple's command line tools on a Mac, python.org on Windows, part of Linux |

The template needs LuaLaTeX with LaTeX 2025-11-01 or later. TeX Live 2026 has it, and so have MacTeX-2026 as its installer leaves it, TeX Live 2025 with all of its updates, the TeX Live of Ubuntu 26.04, and MiKTeX with its updates. pdfLaTeX and XeLaTeX cannot build the template, and a build with one of them stops with a message that says so.

Each system below has a complete install and a small one. The complete TeX Live is a download of about 6 GB that fills about 11 GB of the disk and takes an hour or more. Nothing has to be added to it later, which is why the TeX Users Group recommends it. The small one fills about 1.5 GB, on a Mac less, and takes a few minutes, and one more command adds the packages of the template. If you later load a package of your own that the small install lacks, the build stops with "File ... not found", and `tlmgr install` with the name of the package adds it.

## macOS

MacTeX is TeX Live with an installer for the Mac. MacTeX-2026 needs macOS 11 (Big Sur) or later and runs on Apple silicon and on Intel.

1. Download `MacTeX.pkg` (6.4 GB) from [tug.org/mactex](https://www.tug.org/mactex/mactex-download.html), open it and follow the installer. With [Homebrew](https://brew.sh), `brew install --cask mactex-no-gui` installs the same TeX Live without the applications that come with MacTeX.
2. Open a new Terminal window. A window that was open during the installation does not find the new programs.
3. Go on with [Check the installation](#check-the-installation).

The small install is BasicTeX (134 MB to download). Install `BasicTeX.pkg` from [tug.org/mactex/morepackages.html](https://www.tug.org/mactex/morepackages.html), or run `brew install --cask basictex`. Then, in a new Terminal window:

```
sudo tlmgr update --self
sudo tlmgr install algorithmicx arimo carlito cleveref latexmk lete-sans-math lualatex-math pgfplots placeins tex-gyre tex-gyre-math tocbibind xurl
```

Both installs put TeX Live under `/usr/local/texlive` and its programs on the PATH through `/Library/TeX/texbin`. MacTeX also installs the editor TeXShop and TeX Live Utility, which updates TeX Live.

The first time you type `python3`, macOS may offer to install Apple's command line developer tools. They hold Python, so let it.

## Windows

1. Download `install-tl-windows.exe` from [tug.org/texlive/windows.html](https://tug.org/texlive/windows.html) and run it.
2. Press Install and wait. The installer downloads about 6 GB, which takes an hour or more. It installs into `C:\texlive\2026`; if you change the folder, choose a path without accented or other non-English letters.
3. Open a new terminal (PowerShell or Command Prompt). The installer has put the programs on the PATH of new terminals.
4. Go on with [Check the installation](#check-the-installation).

For the small install, press Advanced in the installer, change the scheme from full to small, and install. Then, in a new terminal:

```
tlmgr install algorithmicx arimo carlito cleveref latexmk lete-sans-math lualatex-math pgfplots placeins tex-gyre tex-gyre-math tocbibind xurl
```

TeX Live for Windows brings its own Perl for `latexmk`, and the complete install brings the editor TeXworks. If the installation fails, the TeX Live page for Windows lists the usual causes; a virus scanner is one of them.

Python is not part of Windows. Install it from [python.org](https://www.python.org/downloads/windows/); the commands below call it `py`. If Windows does not know `py`, write `python` in its place.

### MiKTeX in place of TeX Live

MiKTeX is the other LaTeX distribution for Windows, and the template builds with it too. Install the basic MiKTeX from [miktex.org/download](https://miktex.org/download), then run these three commands in a new terminal:

```
initexmf --set-config-value "[MPM]AutoInstall=1"
miktex packages update
miktex packages install tex-gyre tex-gyre-math arimo carlito lete-sans-math
```

The first one lets MiKTeX download a package without asking when a build first needs it, which is how MiKTeX gets the packages of the template. The second installs the updates, and the third adds the free fonts of the template. MiKTeX Console does all three in its windows, under Settings, Updates and Packages.

MiKTeX has no Perl, which `latexmk` needs. Install [Strawberry Perl](https://strawberryperl.com), or build with the five commands under [Without latexmk](#without-latexmk). The first build takes some minutes longer, because MiKTeX downloads packages during it.

## Linux

The TeX Live that a Linux distribution carries is often older than the template needs. Ubuntu 24.04 has TeX Live 2023, which is too old. Ubuntu 26.04 has TeX Live 2025 with LaTeX 2025-11-01, which is new enough.

### Ubuntu 26.04: with apt

```
sudo apt install texlive-luatex texlive-latex-extra texlive-fonts-extra texlive-science texlive-pictures latexmk tex-gyre
```

These packages take about 3 GB. The package `texlive-full` holds them and the rest of TeX Live, about 8 GB. The package `texlive` alone is not enough.

### Any distribution: TeX Live from the TeX Users Group

The commands below install the current TeX Live for your user into `/usr/local/texlive`, so that later updates need no `sudo`. It can stand beside a TeX Live of the distribution. The installer needs Perl, which every desktop distribution has. Where `wget` is missing, `curl -L -O` with the same address downloads the same file.

```
sudo mkdir -p /usr/local/texlive
sudo chown "$USER" /usr/local/texlive
cd /tmp
wget https://mirror.ctan.org/systems/texlive/tlnet/install-tl-unx.tar.gz
zcat < install-tl-unx.tar.gz | tar xf -
cd install-tl-2*
perl ./install-tl --no-interaction --paper=letter
```

The last command downloads about 6 GB and takes an hour or more. When it ends, it prints the folder of the programs, which has to go on your PATH. Add this line at the end of `~/.bashrc`, or of `~/.zshrc` if your shell is zsh, and open a new terminal:

```
export PATH="/usr/local/texlive/2026/bin/x86_64-linux:$PATH"
```

On a computer with an ARM processor the last folder is `aarch64-linux`. An editor that you start from the desktop menu does not read that file: if it does not find LuaLaTeX, add the same line to `~/.profile` and log in again.

For the small install, add `--scheme=small` to the `install-tl` command. Then, with the PATH set:

```
tlmgr install algorithmicx arimo carlito cleveref latexmk lete-sans-math lualatex-math pgfplots placeins tex-gyre tex-gyre-math tocbibind xurl
```

On another distribution that carries its own TeX Live, install its full TeX Live package and run the check below: it reads the release of LaTeX and says whether it is new enough.

### With Docker in place of an installation

The automated build on GitHub uses the image `texlive/texlive`, and so can you. In the folder of the thesis:

```
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/work" -w /work texlive/texlive:latest latexmk
```

The first run downloads the image (about 2.5 GB). `--user` makes the PDF belong to you and not to root.

## If the installation stops

Many servers hold a copy of TeX Live. The installer, `tlmgr` and the address `mirror.ctan.org` pick one of them, and each call can reach another one. A server that is caught in the middle of its daily update answers with files that do not match their checksums, and now and then one has a faulty certificate. The installer then ends with "Installation failed", `tlmgr` with an error, and `wget` or `curl` with a message about a certificate. Run the same command again, at once or an hour later. This happened several times in the tests for this page, with checksums and with certificates, and each time the same command worked on the next try. The same goes for MiKTeX, whose server did not answer once.

## Check the installation

Open a terminal in the folder of the thesis: type `cd` and a space, drag the folder from the file manager into the terminal window, and press Enter. Then:

```
python3 tools/check_setup.py
```

On Windows the command is `py tools\check_setup.py`. The script needs Python and nothing else. It looks for LuaLaTeX, `latexmk` and BibTeX, reads the release of LaTeX, looks for every package and font the template loads, and builds the first lines of your `thesis.tex` with one line of text as the proof that the installation works. Each line of its report starts with PASS, FAIL or NOTE, and a FAIL line ends with the command that fixes it. This is its report on a small install before the packages of the template are added:

```
LATEX PACKAGES AND FONTS OF THE TEMPLATE
  FAIL  10 of the packages are not installed: algorithmicx arimo carlito cleveref lete-sans-math pgfplots placeins tex-gyre-math tocbibind xurl
          Install with:  tlmgr install algorithmicx arimo carlito cleveref lete-sans-math pgfplots placeins tex-gyre-math tocbibind xurl
```

The number differs from one install to the next. BasicTeX lacks three more, which is why the commands above name 13. When the report ends with "This computer can build the thesis", go on.

## Build the thesis

In a terminal in the folder of the thesis:

```
latexmk
```

That is the whole command. The file `latexmkrc` in the folder tells `latexmk` to build `thesis.tex` with LuaLaTeX, to stop at the first error, and to print the error with its file and line. For a first build `latexmk` runs LuaLaTeX four times, or five times with LaTeX 2025-11-01, and BibTeX in between. That takes two to four minutes for the example thesis. After that it only runs what changed. The result is `thesis.pdf`.

The one-file version is built by naming it:

```
latexmk -lualatex thesis-onefile.tex
```

The option `-lualatex` is needed where the file stands alone, without `latexmkrc` beside it. The result is `thesis-onefile.pdf`, after about half a minute for the file as it comes.

The very first LuaLaTeX run on a new installation indexes the fonts of the computer. It can sit for a few minutes without printing anything, once.

| Command | What it does |
| --- | --- |
| `latexmk` | Builds `thesis.pdf`, running only what changed since the last build |
| `latexmk -g` | Builds everything again |
| `latexmk -c` | Deletes the auxiliary files and keeps the PDF |
| `latexmk -C` | Deletes the auxiliary files and the PDF |

When a build stops, the last lines in the terminal name the file, the line and the error. Fix it and run `latexmk` again. If an error makes no sense after a fix, run `latexmk -C` and build again.

### Without latexmk

These five commands do what `latexmk` does for a first build:

```
lualatex -interaction=nonstopmode -halt-on-error thesis
bibtex thesis
lualatex -interaction=nonstopmode -halt-on-error thesis
lualatex -interaction=nonstopmode -halt-on-error thesis
lualatex -interaction=nonstopmode -halt-on-error thesis
```

With LaTeX 2025-11-01, run LuaLaTeX one more time after these: there the tags of the lists of figures and tables settle one run later. After a change in the text, one or two more LuaLaTeX runs are enough, until the log no longer asks to rerun. After a change in `refs.bib` or in the citations, run all five again.

### In an editor

Any editor works for writing. For the build, the editor has to run LuaLaTeX, and most of them start with pdfLaTeX. If yours does, the build stops with "This template needs LuaLaTeX", and no harm is done.

- **TeXShop** (comes with MacTeX), **TeXworks** (comes with the complete TeX Live on Windows) and **TeXstudio** read the first line of `thesis.tex`, `% !TEX program = lualatex`, and run LuaLaTeX. If one of them does not, choose LuaLaTeX in the menu next to its Typeset or Build button. One press runs LuaLaTeX once, so the page numbers and the bibliography need several presses with BibTeX in between. Run `latexmk` in a terminal for the copy you check and hand in.
- **Visual Studio Code** with the extension LaTeX Workshop builds with `latexmk`, and its first recipe uses pdfLaTeX. Create the file `.vscode/settings.json` in the folder of the thesis with this content, and the extension builds with LuaLaTeX:

  ```json
  {
    "latex-workshop.latex.recipe.default": "latexmk (lualatex)"
  }
  ```

## Set up the checker of the finished PDF

`tools/check_thesis.py` needs two Python packages, PyMuPDF and pikepdf. Install them into a folder `.venv` inside the folder of the thesis, where they touch nothing else on the computer. On macOS and Linux:

```
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python tools/check_thesis.py thesis.pdf
```

On Windows:

```
py -m venv .venv
.venv\Scripts\python -m pip install -r tools\requirements.txt
.venv\Scripts\python tools\check_thesis.py thesis.pdf
```

On Debian and Ubuntu, the first command needs the package `python3-venv` (`sudo apt install python3-venv`). The first two commands are needed once; after that, the third one runs the checker. The README says how to read its report.

## The paper in IEEE journal format

The article in the folder `ieee/` is built with pdfLaTeX and needs a few packages that the thesis does not. A complete TeX Live or MacTeX has them. After a small install:

```
tlmgr install algorithmicx algorithms courier helvetic ieeetran latexmk pgfplots rsfs
```

On a Mac the command starts with `sudo`. On Ubuntu 26.04 with the TeX Live of the distribution:

```
sudo apt install texlive-publishers texlive-science texlive-pictures latexmk
```

MiKTeX fetches the packages during the first build. Then, in a terminal in the folder `ieee/`:

```
latexmk
```

This writes `paper-journal.pdf` in a few seconds. [ieee/README.md](ieee/README.md) has the rest: the files that the paper for IEEE Access needs from IEEE, the figures, and the checker of the paper, which uses the same folder `.venv` as the checker of the thesis. `tools/check_setup.py` tests the installation for the thesis and does not look at these packages.

## The three typefaces

The Library accepts Times New Roman, Arial and Calibri. They belong to Microsoft and Apple, so TeX Live cannot include them. The template uses the typeface when the computer has it and a free stand-in from TeX Live when it does not, and nothing has to be installed for a draft. `tools/check_setup.py` lists which of the three LuaLaTeX finds on your computer.

Build the copy you hand in on a computer that has the typeface you chose. Windows has all three. macOS has Times New Roman and Arial; Calibri is not part of macOS, and Microsoft Office keeps its copy to its own applications. Linux has none of the three. On Debian and Ubuntu, the package `ttf-mscorefonts-installer` installs Times New Roman and Arial after you accept Microsoft's license for them.

LuaLaTeX finds a newly installed font at the next build, without any command.

## Keeping TeX Live current

Updates are not needed to build the thesis. If you want them, `tlmgr update --self --all` installs all of them (`sudo tlmgr update --self --all` on a Mac; TeX Live Utility does the same there). If an update ends with an error, run it again, and then rebuild the formats with `fmtutil-sys --all` (with `sudo` on a Mac): an update that stopped halfway can leave the formats of the older LaTeX in place.

The template was tested with TeX Live 2026 as of December 2026. A later TeX Live, which appears every spring, is installed beside the old one and does not replace it.

## What was tested

On December 11, 2026, the workflow `.github/workflows/install-test.yml` ran the steps of this page on fresh machines of GitHub. On each, `tools/check_setup.py` had to name what was missing and print the command that installs it; with MiKTeX, which fetches packages by itself, it had to pass. After that command, the example thesis was built with each of the three typeface choices, checked with `tools/check_thesis.py` and validated with veraPDF 1.28.2 against PDF/UA-2.

| Machine | Installed as described above | LaTeX | Type in the three PDFs | Each build |
| --- | --- | --- | --- | --- |
| macOS 26, Apple silicon | BasicTeX with Homebrew, then the two `tlmgr` commands | 2025-11-01 | Times New Roman, Arial, Carlito in place of Calibri | 32 of 32 checks, 31 of 31 with Carlito, veraPDF pass |
| Windows Server 2025 | TeX Live, small scheme, then the `tlmgr` command | 2026-11-01 | Times New Roman, Arial, Calibri | 32 of 32 checks, veraPDF pass |
| Windows Server 2025 | MiKTeX 26.5, basic, then the three commands; Perl was on the machine | 2026-11-01 | Times New Roman, Arial, Calibri | 32 of 32 checks, veraPDF pass |
| Ubuntu 26.04 | TeX Live from the TeX Users Group, small scheme, then the `tlmgr` command | 2026-11-01 | the free stand-ins | 31 of 31 checks, veraPDF pass |
| Ubuntu 26.04 | The package `texlive`, then the `apt` command | 2025-11-01 | the free stand-ins | 31 of 31 checks, veraPDF pass |

The checker has one point more where the named typeface is installed. On Ubuntu the workflow also ran the five commands without `latexmk` and the Docker command, and each gave a PDF that passes the checker. On the Mac it also ran the scripts with the Python of Apple's command line tools (3.9.6), then updated TeX Live with `sudo tlmgr update --self --all` and built once more, with LaTeX 2026-11-01: 32 of 32 checks, veraPDF pass. In an earlier run that day the same update had ended with an error, which is the case the advice under [Keeping TeX Live current](#keeping-tex-live-current) is written for.

In a later run that day the workflow also ran `tools/check_colors.py`, which needs Python alone: on the Mac with the Python of Apple's command line tools, on Windows with TeX Live and on Ubuntu with TeX Live from the TeX Users Group. On each it passed the nine color styles, and on Windows it read a color typed with and without quotation marks.

The workflow also ran the steps of [The paper in IEEE journal format](#the-paper-in-ieee-journal-format) on the same five machines: the install command, the figures and the paper of `ieee/`, and `tools/check_paper.py`, which passed the paper on each (28 of 28 points). In a first run, two of the figures had stopped on the Mac at a font that BasicTeX does not have. Its package, `rsfs`, is in the command since then.

Not run: the complete installs (they hold the small install and more of the same TeX Live), the installers' windows on macOS and Windows (the workflow starts the same installers without them), the editors, Overleaf, an Intel Mac, Calibri on a Mac, the Microsoft fonts on Linux, and the repair with `fmtutil-sys --all` after a failed update. The instructions for those follow the documentation of each program.

To run the test again, for example after a change to this page: Actions, "Test the install guide", Run workflow.

# Installing LaTeX and building the thesis

This page takes a computer without LaTeX to a finished `thesis.pdf`, on macOS, Windows and Linux. It has four parts: install TeX Live, check the installation, build the PDF, and set up the checker of the finished PDF. The last section says which of these steps were run on real machines and which were not.

You can also skip the installation. Every push to GitHub builds and checks the PDF there, and Overleaf builds it in the browser; the README describes both.

## What the build needs

| What | Why | Where it comes from |
| --- | --- | --- |
| TeX Live 2026 | It holds LuaLaTeX, the program that builds the PDF, and every package and font the template loads. | MacTeX on a Mac, the TeX Live installer on Windows and Linux |
| `latexmk` | It runs LuaLaTeX and BibTeX as often as the cross-references need. | Part of TeX Live |
| Python 3.9 or later | Only for the scripts in `tools/` that check the installation and the finished PDF. The PDF builds without it. | Part of macOS and Linux, python.org on Windows |

The template needs LuaLaTeX with LaTeX 2025-11-01 or later. TeX Live 2026 has it as installed, and so has TeX Live 2025 with all of its updates. pdfLaTeX and XeLaTeX cannot build the template, and a build with one of them stops with a message that says so.

A complete TeX Live takes about 7 GB on the disk and needs nothing added later, which is why the TeX Users Group recommends it, also for beginners. Each system below also has a small install of under 1 GB, to which ten packages are added.

## macOS

MacTeX is TeX Live with an installer for the Mac. MacTeX-2026 needs macOS 11 (Big Sur) or later and runs on Apple silicon and on Intel.

1. Download `MacTeX.pkg` (6.4 GB) from [tug.org/mactex](https://www.tug.org/mactex/mactex-download.html), open it and follow the installer. With [Homebrew](https://brew.sh), `brew install --cask mactex-no-gui` installs the same TeX Live without the applications that come with MacTeX.
2. Open a new Terminal window. A window that was open during the installation does not find the new programs.
3. Go on with [Check the installation](#check-the-installation).

The small install is BasicTeX (134 MB to download). Install `BasicTeX.pkg` from [tug.org/mactex/morepackages.html](https://www.tug.org/mactex/morepackages.html), or run `brew install --cask basictex`. Then, in a new Terminal window:

```
sudo tlmgr update --self --all
sudo tlmgr install algorithmicx arimo carlito cleveref firamath latexmk lualatex-math pgfplots placeins tex-gyre tex-gyre-math tocbibind xurl
```

Both installs put TeX Live under `/usr/local/texlive` and its programs on the PATH through `/Library/TeX/texbin`. MacTeX also installs the editor TeXShop and TeX Live Utility, which updates TeX Live.

## Windows

1. Download `install-tl-windows.exe` from [tug.org/texlive/windows.html](https://tug.org/texlive/windows.html) and run it. Windows may warn about a program from the internet; the file comes from the TeX Users Group.
2. Press Install and wait. The installer downloads about 7 GB, which takes an hour or more. It installs into `C:\texlive\2026`; if you change the folder, choose one without spaces or accented letters in its path.
3. Open a new terminal (PowerShell or Command Prompt). The installer has put the programs on the PATH of new terminals.
4. Go on with [Check the installation](#check-the-installation).

For the small install, press Advanced in the installer, choose the small scheme in place of the full one, and install. Then, in a new terminal:

```
tlmgr install algorithmicx arimo carlito cleveref firamath latexmk lualatex-math pgfplots placeins tex-gyre tex-gyre-math tocbibind xurl
```

TeX Live for Windows brings its own Perl for `latexmk`, and it installs the editor TeXworks. If the installation fails halfway, a virus scanner is the usual cause: the TeX Live page for Windows has advice.

Python is not part of Windows. Install it from [python.org](https://www.python.org/downloads/windows/); the commands below call it `py`. If Windows does not know `py`, write `python` in its place.

### MiKTeX in place of TeX Live

MiKTeX is the other LaTeX distribution for Windows. It was not tested with this template, and two things differ. MiKTeX has no Perl, which `latexmk` needs: install [Strawberry Perl](https://strawberryperl.com), or build with the five commands under [Without latexmk](#without-latexmk). And MiKTeX starts small and downloads a package when a build first asks for it: allow that when it asks, and install the updates in MiKTeX Console before the first build. `tools/check_setup.py` works with MiKTeX too and says what is missing.

## Linux

The TeX Live of a Linux distribution is often older than the template needs: Ubuntu 24.04, for one, carries TeX Live 2023. Install the current TeX Live from the TeX Users Group in its place, or beside it. The commands below install it for your user into `/usr/local/texlive`, so that later updates need no `sudo`. The installer needs Perl, which every desktop distribution has.

```
sudo mkdir -p /usr/local/texlive
sudo chown "$USER" /usr/local/texlive
cd /tmp
wget https://mirror.ctan.org/systems/texlive/tlnet/install-tl-unx.tar.gz
zcat < install-tl-unx.tar.gz | tar xf -
cd install-tl-2*
perl ./install-tl --no-interaction --paper=letter
```

The last command downloads about 7 GB and takes an hour or more. When it ends, it prints the folder of the programs, which has to go on your PATH. For bash, add this line at the end of `~/.profile`, then log out and log in again:

```
export PATH="/usr/local/texlive/2026/bin/x86_64-linux:$PATH"
```

On a computer with an ARM processor the last folder is `aarch64-linux`. If your shell is zsh, the file is `~/.zshrc`.

For the small install, add `--scheme=small` to the `install-tl` command. Then, with the PATH set:

```
tlmgr install algorithmicx arimo carlito cleveref firamath latexmk lualatex-math pgfplots placeins tex-gyre tex-gyre-math tocbibind xurl
```

### The TeX Live of the distribution

Ubuntu 26.04 carries TeX Live 2025 as of January 2026, which is new enough. There, this one command installs what the template needs, about 3 GB:

```
sudo apt install texlive-luatex texlive-latex-extra texlive-fonts-extra texlive-science texlive-pictures latexmk tex-gyre
```

On another distribution, install its full TeX Live package and run the check below: it reads the release of LaTeX and says whether it is new enough.

### With Docker in place of an installation

The automated build on GitHub uses the image `texlive/texlive`, and so can you. In the folder of the thesis:

```
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/work" -w /work texlive/texlive:latest latexmk
```

The first run downloads the image (about 2.5 GB). `--user` makes the PDF belong to you and not to root.

## Check the installation

In a terminal in the folder of the thesis:

```
python3 tools/check_setup.py
```

On Windows the command is `py tools\check_setup.py`. The script needs Python and nothing else. It looks for LuaLaTeX, `latexmk` and BibTeX, reads the release of LaTeX, looks for every package and font the template loads, and builds the first lines of your `thesis.tex` with one line of text as the proof that the installation works. Each line of its report starts with PASS, FAIL or NOTE, and a FAIL line ends with the command that fixes it. For a small install that lacks the ten packages, for example:

```
  FAIL  10 of the packages are not installed: algorithmicx arimo carlito cleveref firamath latexmk lualatex-math pgfplots placeins tex-gyre tex-gyre-math tocbibind xurl
          Install with:  sudo tlmgr install algorithmicx arimo carlito cleveref firamath latexmk lualatex-math pgfplots placeins tex-gyre tex-gyre-math tocbibind xurl
```

When the report ends with "This computer can build the thesis", go on.

## Build the thesis

In a terminal in the folder of the thesis:

```
latexmk
```

That is the whole command. The file `latexmkrc` in the folder tells `latexmk` to build `thesis.tex` with LuaLaTeX, to stop at the first error, and to print the error with its file and line. `latexmk` runs LuaLaTeX four times and BibTeX in between for a first build, which takes about a minute for the example thesis, and it only runs what changed after that. The result is `thesis.pdf`.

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

After a change in the text, one or two more LuaLaTeX runs are enough, until the log no longer asks to rerun. After a change in `refs.bib` or in the citations, run all five again.

### In an editor

Any editor works for writing. For the build, the editor has to run LuaLaTeX, and most of them start with pdfLaTeX. If yours does, the build stops with "This template needs LuaLaTeX", and no harm is done.

- **TeXShop** (comes with MacTeX), **TeXworks** (comes with TeX Live on Windows) and **TeXstudio** read the first line of `thesis.tex`, `% !TEX program = lualatex`, and run LuaLaTeX. If one of them does not, choose LuaLaTeX in the menu next to its Typeset or Build button. One press runs LuaLaTeX once, so the page numbers and the bibliography need several presses with BibTeX in between. Run `latexmk` in a terminal for the copy you check and hand in.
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

## The three typefaces

The Library accepts Times New Roman, Arial and Calibri, and they belong to Microsoft and Apple, so TeX Live cannot include them. The template uses the typeface when the computer has it and a free stand-in from TeX Live when it does not, and nothing has to be installed for a draft. `tools/check_setup.py` lists which of the three LuaLaTeX finds on your computer.

Build the copy you hand in on a computer that has the typeface you chose. Windows has all three. macOS has Times New Roman and Arial; Calibri comes with Microsoft Office, which keeps its fonts inside its applications where LuaLaTeX does not look, so add it in Font Book if you want it. Linux has none of the three: copy the font files from a computer whose license covers them into `~/.local/share/fonts`, or build the final copy on another computer. On Debian and Ubuntu, the package `ttf-mscorefonts-installer` installs Times New Roman and Arial after you accept Microsoft's license for them.

LuaLaTeX finds a newly installed font at the next build, without any command.

## Keeping TeX Live current

Updates are not needed to build the thesis. If you want them, `tlmgr update --self --all` installs all of them (`sudo tlmgr update --self --all` on a Mac; TeX Live Utility does the same there). The template was tested with TeX Live 2026 as of December 2026. A later TeX Live, which appears every spring, is installed beside the old one and does not replace it.

## What was tested

On December 11, 2026, the workflow `.github/workflows/install-test.yml` ran these steps on fresh machines of GitHub and then built the example thesis with each of the three typefaces, checked every PDF with `tools/check_thesis.py` and validated it with veraPDF:

| System | Installed as described above | Result |
| --- | --- | --- |
| macOS | BasicTeX with Homebrew, then the two `tlmgr` commands | to be filled in |
| Windows | TeX Live, small scheme, then the `tlmgr` command | to be filled in |
| Linux | TeX Live with `install-tl`, small scheme, then the `tlmgr` command; and the Docker command | to be filled in |

Not run: the complete installs (they hold the small install and more of the same TeX Live), the installers' windows on macOS and Windows (the workflow starts the same installers without them), MiKTeX, the editors, and Overleaf. The instructions for those follow the documentation of each program.

To run the test again, for example after a change to this page: Actions, "Test the install guide", Run workflow.

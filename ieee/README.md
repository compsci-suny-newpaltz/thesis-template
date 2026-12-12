# An article in IEEE journal format

This folder holds one example article in the two-column format of the IEEE journals. It belongs to the thesis template as the place to start when work from a thesis becomes a paper. The text of the article is placeholder text: each paragraph says what belongs in its place, and each figure, table, formula, proof, algorithm and reference is an example to copy, change or delete.

The article comes in two forms with the same text. `paper-journal.tex` uses IEEEtran, the LaTeX class of the IEEE Transactions and Journals, which is part of TeX Live and MiKTeX. `paper-access.tex` is in the format of the journal IEEE Access, whose class, fonts and logo IEEE hands out with its own template. Those files are not in this repository, and [The files of IEEE Access](#the-files-of-ieee-access) says where to get them and why.

A paper is not a thesis. The Library's requirements for a master's thesis do not apply to anything in this folder, a paper in this format does not meet them (it is set in two columns of single-spaced 10-point type, and its PDF is not tagged), and it cannot be handed in to the Library in place of the thesis. What applies here is what IEEE and the journal ask for, and [What IEEE asks for](#what-ieee-asks-for) lists that with the pages where IEEE says so.

![The five pages of the example article in the IEEE journal class, side by side. Page 1 has the title, the three authors, the abstract, the index terms and the first sections in two columns. Page 2 has three items across both columns, a figure in two parts on the kernel trick, a table and a diagram of a pipeline, above text with numbered formulas. Page 3 has pseudocode of binary search, a definition, a lemma and a theorem with its proof in the left column, and a table, a bar chart with error bars and a line chart in the right column. Page 4 has a chart of a quantity above its rate of change, a chart of convergence rates on a logarithmic axis, a heat map, and an appendix with a proof. Page 5 has the acknowledgment, six references and three biographies, the first with a placeholder for a photograph.](../docs/preview-ieee.png)

## The two formats

| | IEEE journals | IEEE Access |
| --- | --- | --- |
| File to open | [`paper-journal.tex`](paper-journal.tex) | [`paper-access.tex`](paper-access.tex) |
| Class | `IEEEtran` with the option `journal` | `ieeeaccess`, IEEE's class for that journal, which builds on IEEEtran |
| What the build needs | Packages of TeX Live or MiKTeX | The same packages, and the files of IEEE's template in this folder |
| Page | US Letter, two columns of 3.5 in | 8 by 10.875 in, two columns of 3.36 in |
| Example PDF | [docs/example-ieee-journal.pdf](../docs/example-ieee-journal.pdf), five pages | None in the repository, because the PDF holds IEEE's fonts and logo |
| Choose it for | An IEEE Transactions, Journal or Letters, and a first draft for any IEEE journal | An article for IEEE Access |

A journal can have a template of its own, and some societies use an option of the class, such as `compsoc` for the journals of the IEEE Computer Society. IEEE's [Template Selector](https://template-selector.ieee.org/) hands out the template of each publication. Before you send an article, hold the first lines of that template against `paper-journal.tex`: the class line with its options, and the commands of the title block.

In your own copy, keep the paper you chose and delete the other one. In this repository the two are written by `tools/make_ieee.py` from one text, `tools/ieee-paper.tex`, so that they stay the same article; the script only matters to people who change the template itself.

## Build

In a terminal in this folder:

```
latexmk
```

This writes `paper-journal.pdf`, and `paper-access.pdf` as well once the files of IEEE's template lie in the folder. The file `latexmkrc` tells `latexmk` to run pdfLaTeX, three times with BibTeX in between, which takes a few seconds. The same without `latexmk`:

```
pdflatex paper-journal
bibtex paper-journal
pdflatex paper-journal
pdflatex paper-journal
```

The papers are built with pdfLaTeX and not with LuaLaTeX like the thesis. The class of IEEE Access loads its fonts with a command that only pdfLaTeX has, and IEEE does the final formatting of an accepted article from its source files, so the fewer special requirements the source has, the better.

The figures lie ready as PDF files in `figures/`. The papers include those files, so a paper builds without TikZ and in seconds.

### What has to be installed

A complete TeX Live or MacTeX has everything. After a small install by [INSTALL.md](../INSTALL.md), one more command adds what the papers and their figures need:

```
tlmgr install algorithmicx algorithms courier helvetic ieeetran latexmk pgfplots rsfs
```

On a Mac the command starts with `sudo`. On Ubuntu 26.04 with the TeX Live of the distribution:

```
sudo apt install texlive-publishers texlive-science texlive-pictures latexmk
```

MiKTeX fetches the packages during the first build when it is set up as INSTALL.md describes. Python is needed only for the checker, as for the thesis.

### In an editor and on Overleaf

The first line of both papers, `% !TEX program = pdflatex`, tells TeXShop, TeXworks and TeXstudio which program to run. On Overleaf, upload a zip file of this folder as a new project, leave the compiler at pdfLaTeX, and choose the paper as the main document. For IEEE Access, IEEE's page says to unpack its zip file inside Overleaf: upload the zip file as a new project, and then add the paper, `refs.bib` and the folder `figures` to that project. Neither an editor nor Overleaf was tested with these files.

## The files of IEEE Access

`paper-access.tex` needs IEEE's LaTeX template for IEEE Access beside it: the class `ieeeaccess.cls`, the fonts that the class loads (the files whose names start with `t1`), and the pictures `logo.png`, `notaglinelogo.png` and `bullet.png`.

1. Open [Preparing Your Article](https://ieeeaccess.ieee.org/authors/preparing-your-article/) on the site of IEEE Access and press the button "Download Template" for LaTeX.
2. Unpack the zip file. It holds one folder, `ACCESS_latex_template_` with the date of the template.
3. Copy the files of that folder into this folder, beside `paper-access.tex`.
4. Run `latexmk`. It now builds `paper-access.pdf` as well.

These files are not in the repository, and they should not be added to a public copy of it. The zip file holds no license, IEEE's pages state no permission to pass the class, the fonts or the logo on, and the fonts are commercial typefaces (Formata, Giovanni and Times LT). Every author gets the files from IEEE with the template, so nothing is lost by leaving them out: the paper uses them as soon as they lie beside it. The file `.gitignore` of this folder names them, so `git add` passes them over. For the same reason the repository has no example PDF of this format.

The zip file also holds IEEE's own sample article, `access.tex`, with its pictures, which is why the papers of this folder are named `paper-...`. IEEE's sample explains the commands of the class and IEEE's style in its text and is worth reading once. The template that was used here is dated May 13, 2026. When IEEE publishes a newer one, hold the first lines of its `access.tex` against `paper-access.tex`.

The log of a build with this class holds lines that the class causes by itself and that IEEE's sample article gives as well: for the example, eleven lines "Overfull \hbox" of 505 points from the line at the top of the pages, two of 9 points from the title block, and a few warnings about font shapes. The checker passes over these.

## What is in the folder

| Path | What it holds |
| --- | --- |
| `paper-journal.tex` | The article in the class IEEEtran. |
| `paper-access.tex` | The same article in the class of IEEE Access. |
| `refs.bib` | The sources, with one made-up entry for each usual kind of source. |
| `figures/` | Each figure as a small LaTeX file and as the PDF that it builds, `figure-setup.tex`, which all of them start with, and a `latexmkrc`. |
| `latexmkrc` | Tells `latexmk` to build the papers with pdfLaTeX. |
| `.gitignore` | Keeps IEEE's files and the built papers out of the repository. |

The folder stands on its own: copy it, and you have everything the paper needs. Outside of it are only the checker, `tools/check_paper.py`, its self-test, and the script with its two source files that writes the papers and `figure-setup.tex`.

## Start

1. Choose the format, open its file, and delete the other paper.
2. Fill in the title block: the title, the authors with their IEEE membership, where they work, who paid for the work, and the line at the top of the pages. Every placeholder stands in square brackets.
3. Replace the abstract and the index terms. The comments above them say what IEEE asks of each.
4. Write the sections. Each paragraph of the example says what belongs in its place. The headings are those of a common outline and are yours to change.
5. Put your sources into `refs.bib` and cite them with `\cite{key}`.
6. Make your figures as described under [Figures](#figures).
7. Check the built paper as described under [Checking the paper](#checking-the-paper).

## What the example shows

| Kind | In the example |
| --- | --- |
| Title block with three authors at two institutions, the note on funding and the corresponding author | Page 1 |
| Abstract and index terms | Page 1 |
| Citations of a journal article, a conference paper, a book, a thesis, a report and a web page, and several sources in one pair of brackets | Section I |
| Figure across both columns, in two parts with the labels (a) and (b) | Fig. 1 |
| Table across both columns | Table I |
| Diagram across both columns | Fig. 2 |
| A numbered formula, formulas of several lines with a number each, a rule with cases, vectors in bold | (1) to (5) |
| Pseudocode | Algorithm 1 |
| Definition, lemma and theorem, and a complete proof | Section III-C |
| Table in one column, with means and standard deviations | Table II |
| Charts in one column: bars with error bars, lines, a quantity with its rate of change, rates of convergence on a logarithmic axis, a heat map | Figs. 3 to 7 |
| Appendix with a proof | Appendix A |
| Acknowledgment, references, and biographies with and without a photograph | Last page |

The numbers are those of `paper-journal.pdf`. The class of IEEE Access numbers tables as Table 1 and Table 2 and sets headings in blue capitals. All values in the tables and charts are made up, and the text says so.

## Figures

IEEE prints a figure in one of two widths, 3.5 in for one column and 7.16 in for the page, and asks for type of about 9 to 10 points at the printed size. Each figure of the paper is therefore a small LaTeX file of its own in `figures/` that builds a one-page PDF of exactly that width, and the paper includes the PDF at the width of its column or page. In the class IEEEtran nothing is scaled on the way, so the type in the figure keeps its size.

```latex
\documentclass[11pt]{article}
\input{figure-setup}
\begin{document}
\begin{ieeefigure}{column}      % or {page}
  \begin{tikzpicture}[diagram, alt={What the picture shows.}]
    ...
  \end{tikzpicture}
\end{ieeefigure}
\end{document}
```

In a terminal in `figures/`, `latexmk` builds every figure and `latexmk line-chart.tex` one of them. When a picture is wider than its figure, the build stops and names the excess in points.

| File in `figures/` | Kind | Width |
| --- | --- | --- |
| `kernel-trick.tex` | Points in the plane and in space, in two parts | Page |
| `pipeline.tex` | Diagram of a pipeline | Page |
| `bar-chart.tex` | Grouped bars with error bars | Column |
| `line-chart.tex` | Line chart | Column |
| `value-and-rate.tex` | A quantity and its rate of change, in two parts | Column |
| `convergence-rates.tex` | Rates of convergence on a logarithmic axis | Column |
| `heat-map.tex` | Heat map with numbers (a confusion matrix) | Column |
| `photo-placeholder.tex` | Placeholder for the photograph of an author | 1 in by 1.25 in |

To add a figure, copy the file that is closest to what you need, change it, build it, and include its PDF in the paper inside a `figure` environment (one column) or a `figure*` environment (the page), as the example does.

**Styles and colors.** `figure-setup.tex` holds the colors and the styles of lines, bars and boxes of the thesis template, and its first lines list them. The line `\figurecolors` near its top chooses among the nine color styles: `standard`, `bright` and `classic` mix colors, and `gray`, `blues`, `reds`, `oranges`, `greens` and `purples` are four steps of one color.

**What limits color in a paper.** IEEE shows color figures online at no charge and converts them to gray for print unless the authors pay for color, so a figure has to be readable in gray. Every style pairs each color with a dash pattern, a mark or a fill pattern, and in every style but `bright` the four colors also come out as four different grays. IEEE's template for IEEE Access asks for color figures in RGB or CMYK, which the colors here are (RGB), and for graphs in several colors without gray backgrounds or shading, which the chart styles do not have. IEEE names no contrast ratio. The colors keep the limits of the thesis template: every color reaches 3 to 1 against white, the level for lines, marks and bars, and text is set in the dark `dInk`. The section [Which colors can be used](../README.md#which-colors-can-be-used) of the main README lists every color with its values and its contrast, the colors that are too light, and which colors go together. `python3 tools/check_colors.py --setup ieee/figures/figure-setup.tex` measures the colors of this folder, and `python3 tools/check_colors.py "200,30,30"` a color of your own.

**Type.** The styles set the labels of a picture in 9-point and 10-point Times. A figure of several parts is one file with the labels (a), (b) centered below the parts in 8-point type, which is the style `part label`; the caption in the paper says what each part shows.

**IEEE Access.** The column of the class `ieeeaccess` is 3.36 in wide, a little less than the 3.5 in that IEEE's pages name. A figure file of 3.5 in is therefore printed at 96 percent in that paper, and its type of 9 and 10 points comes out at about 8.6 and 9.6 points, which is inside the 8 to 10 points that the template of IEEE Access names.

**Figures from the thesis.** Because the styles are the same, the `tikzpicture` of a figure of the thesis can be pasted into a figure file. The commands `\vect`, `\mat`, `\norm` and the other notation of `thesis-macros.tex` are defined in `figure-setup.tex` as well. In a test with the 55 example figures of the thesis that are drawn with TikZ, 44 built unchanged at the width of the page. Ten charts came out 2 to 47 points too wide, because a chart fills the whole width here, and need a smaller `width`; one diagram refers to labels of the thesis with `\cref`, which a figure file does not have. At the width of a column 19 built unchanged, mostly charts. A diagram that was drawn for a page of 6.5 in has to be arranged anew for 3.5 in.

**Plots from other programs.** Save the plot as a PDF of the final width with its fonts embedded and its type at 9 to 10 points, and do not let the program trim the margins, which would change the width. With Matplotlib:

```python
import matplotlib.pyplot as plt

plt.rcParams.update({
    "pdf.fonttype": 42,     # TrueType fonts in the PDF; the default, 3, writes Type 3 fonts
    "font.family": "serif",
    "font.size": 9,
})
fig, ax = plt.subplots(figsize=(3.5, 2.2), layout="constrained")   # 3.5 in: one column
ax.plot([1, 2, 3], [2, 4, 8], marker="o")
ax.set_xlabel("Quantity (unit)")
ax.set_ylabel("Other quantity (unit)")
fig.savefig("figures/my-plot.pdf")    # without bbox_inches="tight"
```

**Images.** A photograph, a screenshot or a scan needs at least 300 dots per inch at its printed size, which is 1,050 pixels of width for a column and 2,148 pixels for the page. Line art that is not a vector file needs 600 dots per inch, which is twice as many pixels. IEEE takes PNG and TIFF for images, and JPEG only for the photographs of authors.

**The names of the files.** For the final files of an accepted article, IEEE asks for figure files that are named by the first five letters of the first author's last name and the number of the figure. For an author named Rivera that is `river1.pdf` for Fig. 1, `river.t1.pdf` for a table that is sent as a picture, and `river.png` for the photograph. Rename copies at that point, put them beside the paper, and delete the line `\graphicspath` from it. The guide of IEEE Access for accepted articles asks for separate figure files only where the figures are not part of the manuscript files.

## What IEEE asks for

These points were read on December 11, 2026 from the pages below and from the text of IEEE's template for IEEE Access of May 13, 2026. Read the pages yourself before you send an article, and read the information for authors of your journal, which can ask for more or for less.

- [Submission Guidelines](https://ieeeaccess.ieee.org/authors/submission-guidelines/), [Preparing Your Article](https://ieeeaccess.ieee.org/authors/preparing-your-article/) and the [Post-Acceptance Guide](https://ieeeaccess.ieee.org/authors/post-acceptance-guide/) of IEEE Access
- IEEE Author Center for journals: [Structure Your Article](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-the-text-of-your-article/structure-your-article/), and for graphics [Resolution and Size](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/resolution-and-size/) and [File Formatting](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/file-formatting/)

| IEEE asks for | Where it says so | In the example | How it is checked |
| --- | --- | --- | --- |
| The template of the journal, in two columns, single spaced | Submission Guidelines of IEEE Access | Both papers use IEEE's classes and leave their layout alone. | The checker compares the page size with that of the class. |
| A source file and a PDF with the same content, each of at most 40 MB | Submission Guidelines | The PDF is built from the source. | The checker reads the size of the PDF. |
| An abstract of one paragraph and at most 250 words that can be read alone, without abbreviations, footnotes, references, displayed formulas or tables; 150 to 250 words for IEEE Access | Author Center, Structure Your Article; template of IEEE Access | A placeholder abstract of 207 words. | The checker counts the words and the paragraphs and looks for citations, footnotes, tables and displayed formulas. Abbreviations are yours to check. |
| Index terms: 3 to 10 for IEEE Access, in alphabetical order | Submission Guidelines; template | Four sample terms. | For IEEE Access the checker counts them and tests their order. For other journals it reports them in a NOTE. |
| Figures of 3.5 in (one column) or 7.16 in (the page), not deeper than 8.5 in | Author Center, Resolution and Size; template | Every figure is a file of exactly one of the two widths. | The checker works out the width at which the paper prints each file, and its depth. |
| Type of about 9 to 10 points in a figure at its printed size (the template of IEEE Access: about 8 to 10) | Author Center, File Formatting; template | The styles set 9 and 10 points. | The checker reads the type sizes in each PDF figure at its printed size. |
| Fonts embedded in vector figures, or their text converted to outlines | Author Center, File Formatting | LaTeX embeds the fonts of every figure. | The checker reads the fonts of each figure and of the paper. A Type 3 font is reported in a NOTE. |
| At least 300 dots per inch for photographs and images with shades, 600 for line art | Author Center, Resolution and Size | The figures are vector files. | The checker works out the resolution of every image from its pixels and its printed width. |
| Figure files as PDF, EPS, PS, PNG or TIFF; JPEG only for the photographs of authors | Author Center, File Formatting | PDF files. | The checker reads the kind of every file that the paper includes. |
| The caption below a figure, the title above a table | Template of IEEE Access | As asked. | Checker. |
| "Fig." also at the start of a sentence, "Table" written out, and a formula by its number alone, as in (1) | Template | The text of the example does so and says so. | The checker searches the source for the other spellings. |
| Axis labels in words with the unit in parentheses; no frame around a figure | Template | The charts follow it. | Yours to check. |
| Abbreviations explained where the text first uses them; a zero before a decimal point; the serial comma | Template | The text of the example does so. | Yours to check. |
| A biography of each author after the references, with a photograph of 1 in by 1.25 in where there is one | Submission Guidelines; template | Three sample biographies, one with a placeholder photograph. | The checker measures the photograph. |
| Who paid for the work named in the first footnote; the heading "Acknowledgment" in the singular | Template | As asked. | Yours to check. |
| Content made by an artificial intelligence system (text, figures, images, code) disclosed in the acknowledgment, with the system, the sections and how it was used | Preparing Your Article | The sample acknowledgment says so. | Yours to do. |
| The `.bib` file sent with the article when the references come from BibTeX | Template | `refs.bib` | Yours to do. |

The Author Center gives 8.8 in as the largest depth of a graphic and the template of IEEE Access 8.5 in; the checker uses the smaller one. Beyond these points the checker tests that every figure, table and algorithm has a label and is referred to in the text, which no page of IEEE asks for in these words and every reviewer expects.

## Checking the paper

The checker needs Python with PyMuPDF. The folder `.venv` that [INSTALL.md](../INSTALL.md#set-up-the-checker-of-the-finished-pdf) sets up for the checker of the thesis serves it too. From the main folder of the template:

```
.venv/bin/python tools/check_paper.py                         # every built paper in ieee/
.venv/bin/python tools/check_paper.py ieee/paper-journal.pdf  # one paper
.venv/bin/python tools/check_paper.py --final                 # before you send it
```

The script reads the PDF of the paper, the `.tex` file and the `.log` file beside it, and every figure file that the paper includes. It reports each point of the table above as PASS or FAIL, adds a NOTE where a person has to look or decide, and ends with exit code 1 when a point fails. From the log it reports undefined references and citations, labels that are defined twice, characters that a font lacks, and lines that stick out of their column. With `--final` it also fails on placeholders in square brackets that were never filled in.

It cannot judge the content. At the end of its report it lists what a person still has to check: that every source is real and was read, that the abstract holds no abbreviations, that no figure depends on color alone, and the points of the next section.

`tools/selftest_paper.py` is for people who change the paper or the checker. It builds copies of the paper with one fault each, such as an abstract of 300 words, a caption above its picture, a figure that is printed too small, an image of 75 dots per inch, a font that is not embedded or the words "Figure 1" in the text, and confirms that the checker fails every copy for the right reason.

## Before you send the article

1. Read the information for authors of the journal: its scope, its limits of length, its index terms and its fees. IEEE Access has no page limit and advises authors to stay under 20 pages, and it charges the authors a fee for each accepted article; the amount is on its pages.
2. Run the checker with `--final`, resolve every FAIL and read every NOTE.
3. Open every source of `refs.bib` once more. IEEE Access states that made-up content, such as references that do not exist, leads to rejection.
4. Have the source and the PDF hold the same content and the same authors, and send `refs.bib` with them.
5. Disclose in the acknowledgment what an artificial intelligence system contributed.
6. For IEEE Access: an ORCID identifier for the author who submits, and a biography of each author.
7. IEEE's [LaTeX Analyzer](https://latexqc.ieee.org) takes a zip file of the `.tex` file, the figures and the bibliography and reports whether the article builds for IEEE.
8. After acceptance, IEEE Access asks for the final source files with the biographies and photographs, for a PDF of them named "FINAL Article.pdf", and for a graphical abstract: a figure of the article as a small JPG file, with a caption of at most 60 words. Its Post-Acceptance Guide has the sizes.

If the article reports work of your thesis, cite the thesis; `refs.bib` has an entry of that kind. Do not send the same article to two journals at once, and read what the journal says about earlier versions of a work, such as a thesis in a public repository or a preprint.

## What was tested

Tested on December 11, 2026.

On Linux, with TeX Live 2026 (LaTeX 2026-11-01, pdfTeX 1.40.29) and TeX Live 2025 (LaTeX 2025-11-01, pdfTeX 1.40.27): `paper-journal.tex` and the eight figures build without a warning, and `paper-access.tex` builds with the files of IEEE's template of May 13, 2026 beside it, also with every file of IEEE's zip file in the folder. Both papers have five pages, and the checker passes them: 28 points for the IEEE journal class and 30 for IEEE Access. In the self-test of the checker, all 54 cases behaved as they should on both releases, 26 for the paper in the IEEE journal class and 28 for the paper for IEEE Access. The figure files also build with LuaLaTeX.

On machines of GitHub, the install test of the template (`.github/workflows/install-test.yml`) ran the install command of this page, built the eight figures and `paper-journal.tex`, and ran the checker. The checker passed the paper with 28 points on each of the five: macOS 26 with BasicTeX, Windows with a small TeX Live and with MiKTeX, and Ubuntu 26.04 with a small TeX Live from the TeX Users Group and with the TeX Live of the distribution. On Ubuntu it also ran the four commands without `latexmk` and the self-test for the paper in the IEEE journal class. In a first run, two figures did not build on the Mac: the Times math fonts read the metrics of a script font, and BasicTeX does not have its package, `rsfs`, which the other small installs have. The install command names the package since then.

The automated build of the repository (`.github/workflows/build.yml`) builds the figures and `paper-journal.tex` with TeX Live 2026 and 2025 after every change and runs the checker. `paper-access.tex` is not built on GitHub, because IEEE's files are not in the repository.

Not tested: Overleaf, the editors, IEEE's LaTeX Analyzer and IEEE's submission system, which need an account or a submission. The classes of single IEEE journals and the conference format of IEEEtran are not part of this folder.

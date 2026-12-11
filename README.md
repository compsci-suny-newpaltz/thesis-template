# Master's thesis template, SUNY New Paltz

A LaTeX template for a master's thesis at the State University of New York at New Paltz. The PDF it builds follows the format that the Sojourner Truth Library asks for in its [requirements for master's theses](https://library.newpaltz.edu/policies/masters.html), including the accessibility rules that apply since April 2026. The template holds every section of a thesis with guidance in place of the text, a worked example of each kind of figure, table and result, and a script that checks the finished PDF against the Library's page point by point.

The defaults are for an M.S. in Computer Science. The degree, the department and the program are three lines in `thesis.tex`, so the template serves any master's program of the college.

![Six pages of the example thesis: the title page with the university logo, the committee approval page, a page of diagrams, a page with pseudocode, and two pages of charts.](docs/preview.png)

The whole example is in [docs/example-thesis.pdf](docs/example-thesis.pdf).

## Start

1. Press **Use this template** at the top of the repository page and create your own repository from it, or download the files as a ZIP.
2. Open `thesis.tex` and fill in the block "Thesis details": title, author, degree, department, program, date and committee.
3. Build the PDF in one of three ways.
   - **GitHub.** Every push builds the PDF with TeX Live 2026 and checks it. Open the run under the Actions tab and download `thesis` at the bottom of its page.
   - **Your computer.** [INSTALL.md](INSTALL.md) goes from a computer without LaTeX to the finished PDF on macOS, Windows and Linux. In short: install TeX Live 2026 (MacTeX on a Mac), run `python3 tools/check_setup.py`, which names anything that is missing, and build with `latexmk`.
   - **Overleaf.** Upload the ZIP as a new project, and in the project settings set the compiler to LuaLaTeX and the TeX Live version to 2026. This needs a paid or institutional plan: the free plan stops a build after 10 seconds, which is too short for LuaLaTeX with tagging. The template was not tested on Overleaf.
4. Write your text in `chapters/`. Each chapter file says what belongs in it. Copy what you need from `examples/` and delete the rest.
5. Check the PDF with `tools/check_thesis.py`, as described under [Checking the PDF](#checking-the-pdf).

The first build runs LuaLaTeX four times and takes about a minute for the full example; a later build takes about 15 seconds. LuaLaTeX is required: pdfLaTeX and XeLaTeX cannot write the accessibility tags that the template relies on.

## What is where

| Path | What it holds |
| --- | --- |
| `thesis.tex` | Start here: your details, six choices, and the list of chapters. |
| `INSTALL.md` | How to install LaTeX on macOS, Windows and Linux, and how to build the PDF. |
| `thesis-setup.tex` | The format: page layout, fonts, headings, colours, and the environments for pseudocode, listings and notes. You rarely edit it. |
| `thesis-macros.tex` | Your own commands and hyphenation exceptions. |
| `refs.bib` | Your sources, with one sample entry for each kind of source. |
| `chapters/` | Front matter (`00-...`), nine chapters (`c01` to `c09`) and two appendices (`aA`, `aB`). Add, remove, rename and reorder them in `thesis.tex`. |
| `examples/` | One file for each kind of figure, table and result, with comments that explain it. |
| `figures/` | Image files, and plots made by scripts. |
| `data/` | CSV files that charts read. |
| `tools/` | The check of the installation, the checker of the PDF, the list of open notes, and the scripts that made the sample data and the sample plot. |
| `docs/` | The example PDF and the preview picture of this page. |
| `latexmkrc` | Tells `latexmk` to build `thesis.tex` with LuaLaTeX. |
| `.github/workflows/` | `build.yml` is the automated build and check. `install-test.yml` runs the steps of `INSTALL.md` on macOS, Windows and Linux. |

## The choices in thesis.tex

| Line | Values | What it does |
| --- | --- | --- |
| `\thesisfont` | `times`, `arial`, `calibri` | The typeface of the text. These are the three the Library accepts. |
| `\thesislogo` | `yes`, `no` | The university logo on the title page. The Library's sample title page has none. |
| `\thesisdedication` | `yes`, `no` | A dedication page after the abstract. |
| `\thesisnotes` | `yes`, `no` | Print the notes that start with a star. |
| `\thesisfrontnumbers` | `yes`, `no` | Print the page number on the title page and the approval page. Both pages are counted either way. |
| `\thesisheadings` | `department`, `plain` | Centred headings in capitals for chapters, or the headings of the LaTeX `report` class. |

## How the template meets the Library's requirements

The requirements were read on December 11, 2026 from the Library's page, which was last modified on November 1, 2026. Read the page yourself before you hand in: it can change, and it holds the deadlines of each semester.

| The Library asks for | The template | How it is checked |
| --- | --- | --- |
| "a single PDF, including the title and thesis approval pages" | `thesis.tex` builds one PDF. `chapters/00-front.tex` sets the title page and the committee approval page with the wording of the Library's sample pages. | The checker looks for that wording on pages 1 and 2. |
| Typed names of the committee on the approval page, and no signatures | `\thesiscommittee` in `thesis.tex` holds the names, roles and departments. | The checker looks for signature lines and pictures on the approval page. |
| "Standard 1-inch margins on all sides." | US Letter with one-inch margins. The page number stands in the bottom margin. | The checker draws every page and measures where the ink ends. |
| "Times new roman, calibri, or arial" | `\thesisfont` selects one of the three. | The checker reads the fonts in the PDF and counts the characters set in each. |
| "double-spaced" | The text is double-spaced: 24 points from baseline to baseline for 12-point type. | The checker measures the distance between consecutive lines of running text. |
| "a 12-point font" | The class is loaded at 12 points. | The checker reads the size of every piece of text. |
| "Pagination must be correct (each page numbered)." | Roman numbers for the front matter, arabic numbers from 1 for the text. The title page and the approval page are counted as i and ii and print no number, as in the Library's samples. | The checker reads the number printed on every page and tests the sequence. |
| "The main text is preceded by the title page and thesis approval page." | The order is fixed in `chapters/00-front.tex`. | The checker tests the order. |
| A title for the document | The title of the thesis becomes the title of the PDF, and the PDF asks the reader program to show it. | Checker. |
| The language set to English | `lang = en-US` in `\DocumentMetadata`. | Checker. |
| Headings and structural tags for navigation | LaTeX tags the PDF while it builds it (PDF/UA-2). Chapters, sections and subsections become headings of levels 1, 2 and 3, and the PDF has bookmarks. | The checker tests that the PDF is tagged and that no heading level is skipped. veraPDF tests the tags against PDF/UA-2. |
| Alt text for images and figures | Every example carries `alt={...}`. Every formula gets alt text and MathML by itself. | The checker tests every figure and formula in the tags, and finds a caption whose picture is missing from them. |
| Clearly formatted tables with headers | Row 1 of every table is tagged as its header row; `examples/tables/grouped-columns-table.tex` shows two header rows. | The checker tests that every table has header cells. |
| Bullets or numbers for formatted lists | `itemize`, `enumerate` and `description` make real lists. | The checker counts the tagged lists and finds bullets typed by hand. |
| Colors with adequate contrast to their background | Six colours that each reach 4.5 to 1 on white, and tints for backgrounds. | The checker compares the colour of every piece of text with what is drawn behind it. |

Single-spaced by design are captions, footnotes, tables, code, pseudocode, the entries of the bibliography and the table of contents. That is the custom in most theses, and the Library's page lists no exceptions to double spacing, so ask your advisor or the Library if in doubt. To double-space the bibliography, delete the line that the comment in `thesis.tex` points to. If your committee wants the wider double spacing of Microsoft Word (27.6 points for Times New Roman), replace `\doublespacing` in `thesis-setup.tex` by `\setstretch{1.9}`.

## The examples

Each file in `examples/` is one complete figure, table or block with comments. A chapter includes it with `\input`, so the example PDF shows all of them. The numbers below are those of the example PDF.

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Timeline | `figures/timeline.tex` | Figure 2.1 |
| Photograph, screenshot or scan from a file | `figures/image-from-file.tex` | Figure 2.2 |
| Illustration of a calculation | `figures/calculation-illustration.tex` | Figure 2.3 |
| Plot of a function | `figures/function-plot.tex` | Figure 3.1 |
| Architecture diagram | `figures/architecture-diagram.tex` | Figure 4.1 |
| Pipeline | `figures/pipeline-diagram.tex` | Figure 4.2 |
| Sequence diagram | `figures/sequence-diagram.tex` | Figure 4.3 |
| State diagram | `figures/state-diagram.tex` | Figure 4.4 |
| Two panels in one figure | `figures/two-panel-diagram.tex` | Figure 4.5 |
| Byte layout of a message | `figures/byte-layout.tex` | Figure 4.6 |
| Tree | `figures/tree-diagram.tex` | Figure 4.7 |
| Graph with weighted edges | `figures/graph-diagram.tex` | Figure 4.8 |
| Flowchart | `figures/flowchart.tex` | Figure 4.9 |
| Bar chart | `figures/bar-chart.tex` | Figure 7.1 |
| Grouped bars with error bars | `figures/bar-chart-error-bars.tex` | Figure 7.2 |
| Stacked bars | `figures/stacked-bar-chart.tex` | Figure 7.3 |
| Horizontal bars | `figures/horizontal-bar-chart.tex` | Figure 7.4 |
| Line chart | `figures/line-chart.tex` | Figure 7.5 |
| Logarithmic axes, data read from a CSV file | `figures/log-scale-chart.tex` | Figure 7.6 |
| Lines with a shaded band | `figures/line-chart-with-band.tex` | Figure 7.7 |
| Two charts with a shared axis | `figures/two-panel-chart.tex` | Figure 7.8 |
| Histogram | `figures/histogram.tex` | Figure 7.9 |
| Cumulative distribution | `figures/cdf-chart.tex` | Figure 7.10 |
| Box plots | `figures/box-plot.tex` | Figure 7.11 |
| Scatter plot with a fitted line | `figures/scatter-plot.tex` | Figure 7.12 |
| Heat map, confusion matrix | `figures/heat-map.tex` | Figure 7.13 |
| Plot made by a script (Python, R, MATLAB) | `figures/plot-from-script.tex` | Figure 7.14 |
| Placeholder for a figure that waits for a result | `figures/pending-figure.tex` | Figure 7.15 |
| Basic table | `tables/basic-table.tex` | Table 5.1 |
| Table that describes the test systems | `tables/setup-table.tex` | Table 6.1 |
| Table with notes under it | `tables/table-with-notes.tex` | Table 6.2 |
| Results with mean and standard deviation | `tables/results-table.tex` | Table 7.1 |
| Grouped columns, two header rows | `tables/grouped-columns-table.tex` | Table 7.2 |
| Comparison of related approaches | `tables/comparison-table.tex` | Table 8.1 |
| Long table over several pages | `tables/long-table.tex` | Table A.1 |
| Numbered equations, aligned equations, cases | `other/equations.tex` | Equations 3.1 to 3.4 |
| Pseudocode | `other/pseudocode-routing.tex`, `other/pseudocode.tex` | Algorithms 4.1 and 4.2 |
| Definition, lemma, theorem and proofs | `other/theorem-and-proof.tex` | Definition 4.1 to Theorem 4.3 |
| Code listing | `other/code-listing.tex` | Listing 5.1 |

All numbers in the examples are made up and say so in their captions. `tools/make_example_data.py` wrote the CSV files in `data/`, and `tools/make_example_figures.py` drew `figures/example-plot.pdf` and `figures/example-image.png`.

## What you have to do for accessibility

The template tags the structure. The content is yours, and these rules keep it accessible.

1. Give every picture alt text: `alt={...}` on every `tikzpicture` and every `\includegraphics`. Say what the picture shows and give the numbers a reader needs. A `tikzpicture` without `alt` produces no warning and disappears from the tags.
2. Type tables as tables and code as text. A screenshot of a table or of code cannot be read aloud or searched.
3. Use `itemize`, `enumerate` and `description` for lists. Never type a dash or a number at the start of a line to make one.
4. Use `\chapter`, `\section`, `\subsection` in order, and never bold text in place of a heading.
5. Tell lines and bars apart by pattern or shape as well as by colour. The chart styles `series a` to `series d` and `bars a` to `bars d` do this.
6. Use the six colours of `thesis-setup.tex` for text and lines. Pale tints are for backgrounds only.
7. Give a formula alt text in words where its LaTeX source would not help a listener: `\mathalt{words}{formula}`.

Some packages do not work with tagging. These were tested with the two LaTeX releases the template supports, and the template has a replacement for each.

| Package | LaTeX of TeX Live 2025 | LaTeX of TeX Live 2026 | Use instead |
| --- | --- | --- | --- |
| `titlesec` | Section headings lose their heading tag. | `\titleformat` is ignored, with a warning. | `\thesisheadings`, or the heading block in `thesis-setup.tex` |
| `subcaption` | The captions of the panels are tagged as plain paragraphs. | The same. | One picture with panels labelled (a) and (b), as in the two-panel examples |
| `multirow` | The span is not recorded in the tags. | The same. | Repeat the value, or group columns with `\multicolumn` |
| `listings` | The build stops with an error. | Works. | The `listing` environment around `verbatim` |
| `float` with `[H]` | The figure loses its structure in the tags. | Works. | `[htbp]` and `\FloatBarrier` |
| `algorithm` | The caption is not tagged. | Works. | The `pseudocode` environment |

## Notes that start with a star

While you write, mark what is still open, so that nothing is forgotten in the PDF you hand in.

| Command | Use |
| --- | --- |
| `\fixnote{text}` | Something to write, confirm or fix. |
| `\blank` and `\waiting{what}` | A blank for a value that is not known yet, and what it waits for. |
| `\pendingfigure{label}{caption}{what it waits for}{steps}` | A placeholder figure with its number and caption. |

Each prints with a star in the PDF. `python3 tools/notes.py thesis.aux` lists them all with their pages.

## Checking the PDF

```
python3 -m venv .venv                                        # once
.venv/bin/python -m pip install -r tools/requirements.txt    # once
.venv/bin/python tools/check_thesis.py thesis.pdf            # while writing
.venv/bin/python tools/check_thesis.py thesis.pdf --final    # before handing in
```

The first two lines put the two Python packages of the checker into a folder `.venv` beside the thesis. On Windows the commands differ a little: see [INSTALL.md](INSTALL.md#set-up-the-checker-of-the-finished-pdf).

The checker measures the PDF itself, so it does not depend on how the PDF was made. It reports every point of the table above as PASS or FAIL, adds a NOTE where a person has to look or decide, and ends with exit code 1 when a point fails. With `--final` it also fails on placeholders in square brackets, star notes and blanks. It reads `thesis.log` beside the PDF and reports undefined references, missing characters and lines that stick out of the text area.

The checker cannot judge whether an alt text describes its picture well, whether the reading order makes sense, or whether the names on the approval page are right. It lists these at the end of its report.

[veraPDF](https://verapdf.org) validates the tags against the PDF/UA-2 standard rule by rule, and the automated build runs it after the checker. With Docker:

```
docker run --rm -v "$PWD:/data" verapdf/cli:v1.28.2 --flavour ua2 --format text --verbose thesis.pdf
```

The two tools test different things. veraPDF passes a PDF in which a picture has no alt text or a table has no header cells, because LaTeX then leaves the picture out of the tags and a table without header cells is still valid. The checker fails both.

`.venv/bin/python tools/selftest.py` is for people who change the template or the checker. It builds copies of the template with one fault each, such as margins of 0.9 inch, 11-point type, a diagram without alt text or a list typed by hand, and confirms that the checker fails every copy for the right reason.

Tested on December 11, 2026. On Linux, the example thesis was built with TeX Live 2026 (LaTeX 2026-11-01) and with TeX Live 2025 (LaTeX 2025-11-01), with both values of `\thesisheadings` on each, and on TeX Live 2026 with each of the three typeface choices. On fresh macOS, Windows and Ubuntu machines of GitHub it was built after an installation by the steps of [INSTALL.md](INSTALL.md), with TeX Live on each, with MiKTeX on Windows and with the TeX Live of Ubuntu 26.04; the table at the end of that page has the details. In every one of these builds the PDF passes every point of the checker, 31 of them and one more where the named typeface is installed, and veraPDF 1.28.2 reports it compliant with PDF/UA-2. The Windows builds are set in Times New Roman, Arial and Calibri, the macOS builds in Times New Roman, Arial and Carlito (a Mac has no Calibri), and the Linux builds in the free stand-ins (see Typefaces below). Overleaf and the editors were not tested.

## Before you hand in

1. Build the final PDF on a computer that has the typeface you chose. Windows comes with all three, and macOS with Times New Roman and Arial. Where the typeface is missing, as in the automated build, a free stand-in takes its place and the checker says so in a NOTE.
2. Run the checker with `--final` and resolve every FAIL. Read every NOTE.
3. Read the alt texts once more, and listen to a few pages with a screen reader.
4. Check the names, roles and departments on the approval page with your advisor.
5. Sign the SOAR Thesis Release Form and scan it as a separate PDF. The signatures go on that form and not into the thesis.
6. Send both PDFs to thesis@library.newpaltz.edu before the deadline on the Library's page.

The Library asks students to seek departmental guidance on accessibility and cannot repair a PDF itself.

## Typefaces

| `\thesisfont` | Used when installed | Otherwise | Math |
| --- | --- | --- | --- |
| `times` | Times New Roman | TeX Gyre Termes | TeX Gyre Termes Math |
| `arial` | Arial | Arimo, then TeX Gyre Heros | Fira Math |
| `calibri` | Calibri | Carlito | Fira Math |

The free typefaces come with TeX Live. Arimo and Carlito have the letter widths of Arial and Calibri, and TeX Gyre Termes is close to Times New Roman, so only a few line breaks and page breaks move when the named typeface replaces its stand-in. Check the page breaks once more in that final build. Code is set in Latin Modern Mono.

## When something goes wrong

- **The build stops with "This template needs LuaLaTeX".** pdfLaTeX or XeLaTeX ran the file. Build with `latexmk`, or choose LuaLaTeX in your editor or in the project settings on Overleaf.
- **The build stops with "This template needs LaTeX 2025-11-01 or later".** The LaTeX installation is too old. Install TeX Live 2026 as [INSTALL.md](INSTALL.md) describes, or choose TeX Live 2026 in the project settings on Overleaf.
- **`latexmk` or `lualatex` is not found, or a package or a font is missing.** Run `python3 tools/check_setup.py`. It names what is missing and prints the command that installs it.
- **"Infinite glue shrinkage found in box being split" in the log.** LaTeX 2025-11-01 raises this report itself where a long table crosses a page, and carries on. TeX Live 2025, the TeX Live of Ubuntu 26.04 and MacTeX-2026 before its first update print it. The page is not affected, the checker lists it as a NOTE, and LaTeX 2026-11-01 no longer prints it.
- **The checker reports that the heading settings do not fit the LaTeX release, or the log holds "Unknown template key".** The department style sets LaTeX's heading code, which is still under development, and a release newer than the tested ones has renamed a setting. Set `\thesisheadings` to `plain` in `thesis.tex`, or build with TeX Live 2026.
- **The automated build should use another TeX Live.** It uses TeX Live 2026, the release the template was tested with, so that a thesis builds the same way for as long as it is written. The image names are at the top of `.github/workflows/build.yml`.
- **A picture is missing from the tags.** It has no `alt={...}`. The checker reports the page.
- **Builds are slow.** Set `tagging = off` in `\DocumentMetadata` while you write, and back to `on` before you check and hand in. One pass over the full example takes about 13 seconds with tagging and about 8 seconds without it.
- **A checker of your department only accepts PDF/UA-1.** The comment above `\DocumentMetadata` in `thesis.tex` says what to change.
- **A fix does not seem to arrive in the PDF.** Delete the auxiliary files with `latexmk -C` and build again.

## License

The template is under the MIT License, see [LICENSE](LICENSE). The thesis you write with it is yours, and it does not have to mention the template. The logo in `figures/newpaltz-logo.png` belongs to SUNY New Paltz and is not covered by the license.

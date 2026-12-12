# Master's thesis template, SUNY New Paltz

A LaTeX template for a master's thesis at the State University of New York at New Paltz. The PDF it builds follows the format that the Sojourner Truth Library asks for in its [requirements for master's theses](https://library.newpaltz.edu/policies/masters.html), including the accessibility rules that apply since April 2026. A script checks the finished PDF against the Library's page point by point.

The template comes in two versions with the same format. The one-file version is a single file to fill in. The full template has a file for each chapter, with guidance in place of the text, and 83 worked examples to copy from: diagrams, geometry in two and three dimensions, charts of every common kind, heat maps, tables, equations, lemmas and theorems with their proofs, pseudocode and code.

The defaults are for an M.S. in Computer Science. The degree, the department and the program are three lines at the top, so the template serves any master's program of the college. The chapters and the examples are written to fit a thesis about a system, about a learning method, about an algorithm or about a proof.

The folder [`ieee/`](ieee/) holds a companion that is not a thesis: an example article in IEEE journal format, for the paper that comes out of the work of a thesis. The Library's requirements do not apply to it, and [A paper in IEEE journal format](#a-paper-in-ieee-journal-format) says what does.

![Ten pages of the example thesis in two rows. Top row: the title page with the university logo, an architecture diagram and a pipeline, vectors in the plane and a matrix as a map of the plane, the kernel trick with pseudocode of a training loop, and a diagram of how the results of a chapter depend on each other. Bottom row: a theorem and a corollary with their proofs, a heat map of hyperparameters above a table with notes, a quantity charted with its rate of change, a confusion matrix with ROC curves, and the nine color styles side by side.](docs/preview.png)

## The two versions

| | One file | Full template |
| --- | --- | --- |
| File to open | [`thesis-onefile.tex`](thesis-onefile.tex) | [`thesis.tex`](thesis.tex) |
| What it is | The whole template in one file: your details, the format, the front matter, five short chapters, the bibliography and an appendix | A file for each chapter, the format and your own commands in files of their own, the examples, sample data and the tools |
| Examples in it | Ten: a diagram, equations, pseudocode, a theorem with its proof, a code listing, a table, a bar chart, a line chart, a heat map and a placeholder figure | All 83 |
| Example PDF | [docs/example-onefile.pdf](docs/example-onefile.pdf), 22 pages | [docs/example-thesis.pdf](docs/example-thesis.pdf), 80 pages |
| Choose it for | A short thesis, a first draft, Overleaf, or a look at the whole setup in one place | A long thesis, many figures or proofs, and work in a repository with an automated build |

Both are made from the same format code and pass the same checks. To move from the one file to the full template later, copy your details into `thesis.tex` and your chapters into `chapters/`.

## Install

The template needs LuaLaTeX and LaTeX 2025-11-01 or later. pdfLaTeX and XeLaTeX cannot write the accessibility tags that the template relies on. There are three ways to build the PDF.

1. **On your computer.** [INSTALL.md](INSTALL.md) goes from a computer without LaTeX to the finished PDF, step by step, on macOS, Windows and Linux. In short: install TeX Live 2026 (MacTeX on a Mac) and run `python3 tools/check_setup.py`. It tests the programs, the LaTeX release, the packages and the fonts, and prints the one command that installs what is missing.
2. **On GitHub, with nothing to install.** Create your own repository with **Use this template** at the top of the repository page. Every push then builds `thesis.tex` with TeX Live 2026 and checks the PDF. Open the run under the Actions tab and download `thesis` at the bottom of its page.
3. **On Overleaf.** Upload the files as a new project, and in the project settings set the compiler to LuaLaTeX and the TeX Live version to 2026. This needs a paid or institutional plan: the free plan stops a build after 10 seconds, which is too short for LuaLaTeX with tagging. The template was not tested on Overleaf.

On your computer, in a terminal in the folder of the files:

```
latexmk                                # the full template: writes thesis.pdf
latexmk -lualatex thesis-onefile.tex   # the one-file version: writes thesis-onefile.pdf
```

The first build of the full example runs LuaLaTeX four times, or five times with LaTeX 2025-11-01, and takes two to four minutes. The one-file version takes about half a minute. One run over the full example takes about 28 seconds.

## The one-file template

1. Download [`thesis-onefile.tex`](thesis-onefile.tex) into an empty folder. For the university logo on the title page, put [`figures/newpaltz-logo.png`](figures/newpaltz-logo.png) beside it in a folder named `figures`. Without that file the title page has no logo.
2. Fill in the block "Thesis details" at the top: title, author, degree, department, program, date and committee. The seven choices below it take one word each and are the same as in the full template.
3. Pass over the block "THE FORMAT", which you do not need to read, and write after the line "YOUR THESIS STARTS HERE". The five chapters there hold short guidance and the ten examples. Replace them with your text.
4. Build with `latexmk -lualatex thesis-onefile.tex`. Your sources stand inside the file, between `\begin{filecontents*}` and `\end{filecontents*}` near its end, and the build writes them to `thesis-onefile.bib`.
5. Check the PDF as described under [Checking the PDF](#checking-the-pdf). The checker reads any PDF: `tools/check_thesis.py thesis-onefile.pdf`.

For more kinds of figures and tables, paste a file from `examples/` into your file. Every style and command that the examples use is already in the file. A few examples read a file from `data/` or `figures/`, which you then copy as well, and a few refer to the label of a section or of another example, which you replace by your own.

`thesis-onefile.tex` is written by `tools/make_onefile.py` from the files of the full template and from `tools/onefile-body.tex`, which holds its five chapters. If you change the format or the examples in a copy of this repository, run the script again; the automated build of this repository fails when the file is out of date. If you write your thesis with the full template, delete the three files.

## The full template

### Start

1. Press **Use this template** at the top of the repository page and create your own repository from it, or download the files as a ZIP.
2. Open `thesis.tex` and fill in the block "Thesis details": title, author, degree, department, program, date and committee.
3. Build the PDF in one of the three ways under [Install](#install).
4. Write your text in `chapters/`. Each chapter file says what belongs in it. Keep the chapters that your thesis needs and take the others out of the list in `thesis.tex`.
5. Copy what you need from `examples/` and delete the rest.
6. Check the PDF with `tools/check_thesis.py`, as described under [Checking the PDF](#checking-the-pdf).

### What is where

| Path | What it holds |
| --- | --- |
| `thesis.tex` | Start here: your details, seven choices, and the list of chapters. |
| `thesis-setup.tex` | The format: page layout, fonts, headings, colors, the styles of diagrams and charts, and the environments for statements, pseudocode, listings and notes. You rarely edit it. |
| `thesis-macros.tex` | Your own commands and hyphenation exceptions. It starts with commands for vectors, matrices, norms and similar notation. |
| `refs.bib` | Your sources, with one sample entry for each kind of source. |
| `chapters/` | Front matter (`00-...`), ten chapters (`c01` to `c10`) and two appendices (`aA`, `aB`). Add, remove, rename and reorder them in `thesis.tex`. |
| `examples/` | One file for each kind of figure, table, formula, proof and listing, with comments that explain it. |
| `figures/` | Image files, and plots made by scripts. |
| `data/` | CSV files that charts read. |
| `tools/` | The check of the installation, the checker of the PDF, the measure of colors, the list of open notes, the scripts that made the sample data and the sample plot, the script that writes the one-file version, and the checker and the script of the paper in `ieee/`. |
| `docs/` | The example PDFs and the preview pictures. |
| `thesis-onefile.tex` | The one-file version of the template. |
| `ieee/` | An example article in IEEE journal format with its figures. It is not part of the thesis: see [A paper in IEEE journal format](#a-paper-in-ieee-journal-format). |
| `INSTALL.md` | How to install LaTeX on macOS, Windows and Linux, and how to build the PDF. |
| `latexmkrc` | Tells `latexmk` to build `thesis.tex` with LuaLaTeX. |
| `.github/workflows/` | `build.yml` is the automated build and check, of the thesis and of the paper in `ieee/`. `install-test.yml` runs the steps of `INSTALL.md` on macOS, Windows and Linux. |

### The chapters

The ten chapter files cover the common kinds of thesis, and no thesis needs all of them. Rename a chapter after what it holds.

| File in `chapters/` | Chapter | Keep it when |
| --- | --- | --- |
| `c01-introduction.tex` | Introduction | Always. |
| `c02-background.tex` | Background | Always. |
| `c03-problem.tex` | Problem Statement | Always. It may be short, or a section of the introduction. |
| `c04-approach.tex` | Approach | Always: the design of a system, a model and how it is trained, or an algorithm or a construction. Name it Design, Model, Method or Algorithm. |
| `c05-analysis.tex` | Analysis | The thesis proves something: that an algorithm is correct, how long it runs, a bound, a rate of convergence. In a theoretical thesis this is the main chapter. |
| `c06-implementation.tex` | Implementation | The thesis has a program. |
| `c07-method.tex` | Evaluation Method | The thesis has experiments or measurements: data, setup, hyperparameters, measures. |
| `c08-results.tex` | Results and Discussion | The same. It holds most of the charts. |
| `c09-related.tex` | Related Work | Always. Some theses place it after the background. |
| `c10-conclusion.tex` | Conclusion and Future Work | Always. |
| `aA-supplementary.tex`, `aB-reproduction.tex` | Appendices | Full tables and long proofs, and how to reproduce the results. |

The front matter is in `00-front.tex` (title page, approval page and the order of what follows), `00-abstract.tex`, `00-acknowledgments.tex`, `00-dedication.tex`, `00-terms.tex` and `00-symbols.tex`. The lists of terms and of symbols are optional.

### The choices in thesis.tex

| Line | Values | What it does |
| --- | --- | --- |
| `\thesisfont` | `times`, `arial`, `calibri` | The typeface of the text. These are the three the Library accepts. |
| `\thesislogo` | `yes`, `no` | The university logo on the title page. The Library's sample title page has none. |
| `\thesisdedication` | `yes`, `no` | A dedication page after the abstract. |
| `\thesisnotes` | `yes`, `no` | Print the notes that start with a star. |
| `\thesisfrontnumbers` | `yes`, `no` | Print the page number on the title page and the approval page. Both pages are counted either way. |
| `\thesisheadings` | `department`, `plain` | Centered headings in capitals for chapters, or the headings of the LaTeX `report` class. |
| `\thesiscolors` | `standard`, `bright`, `classic`, `gray`, `blues`, `reds`, `oranges`, `greens`, `purples` | The colors of all charts and diagrams. |

### Colors of charts and diagrams

Every chart and diagram takes its colors from four names, `dFirst` to `dFourth`, and `\thesiscolors` decides which colors those are. Changing the one word recolors every figure of the thesis.

| `\thesiscolors` | The four colors | Choose it when |
| --- | --- | --- |
| `standard` | Blue, orange, green and purple | You have no reason for another. It is the default. |
| `bright` | The blue, vermilion, green and pink of Okabe and Ito | You want lighter colors, for charts that are read on a screen. |
| `classic` | Blue, red, black and gray | You want blue and red, with black and gray beside them. |
| `gray` | Black and three grays | The thesis is printed in black and white. |
| `blues`, `reds`, `oranges`, `greens`, `purples` | Four steps of one color, from dark to light | The series have an order, or the figures should stay in one color. |

Figure 8.31 of the example thesis draws the same lines and bars in the nine styles. One picture can differ from the rest: `\begin{tikzpicture}[color style=gray, ...]`. A color of a style can be used by its name as well, as in `draw=reds2`.

No chart relies on color alone: `series a` to `series d` give each line its own dash pattern and mark, and `bars a` to `bars d` give each bar its own fill pattern. Text stays in the two dark colors `dInk` and `dGray`, and a fill behind text is a tint of 40 percent or less.

### Which colors can be used

Other colors can be used as well. Three things limit a color. The first is the one the Library names.

**Contrast with the page.** The Library asks for "colors with adequate contrast to their background" and points to the Web Content Accessibility Guidelines 2.1. Their level AA gives the numbers: a contrast ratio of 4.5 to 1 for text, and 3 to 1 for text of 18 points or more (14 points when bold) and for the lines, marks and bars that a reader needs to understand a figure. Black on white is 21 to 1. On the white page that means:

| A color with a contrast of | can be |
| --- | --- |
| 4.5 to 1 or more | text, lines, marks and fills |
| 3 to 1 or more, and less than 4.5 to 1 | lines, marks and fills, and text of 18 points or more, but no smaller text |
| less than 3 to 1 | a fill with an outline in a dark color and a label, but no line, mark or text |

**Never color alone.** Whatever differs in color also differs in dash pattern, mark, fill pattern or label. The same guidelines ask for this.

**Colors side by side stay apart.** Two colors that most readers tell apart at a glance can be one color for a reader with a color vision deficiency, and one gray in a black-and-white print. A red and a green of the same lightness are the known case, and a blue and a purple are another. No standard gives a number for this. The template uses a rule of thumb, which `tools/check_colors.py` explains and applies.

![Every color of the template with its red, green and blue values and its contrast with white, and seven color names of LaTeX that are too light for lines and text](docs/colors.png)

**The colors of the template.** The table gives each color as red, green and blue from 0 to 255 and, in parentheses, its contrast with white. All 36 reach 3 to 1, so all can be lines, marks and fills, and the ones from 4.5 can be text. The picture above is Figure 8.32 of the example thesis.

| Style | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| `standard` | `15,118,210` (4.62) | `200,122,10` (3.36) | `10,106,56` (6.70) | `131,0,135` (9.07) |
| `bright` | `0,114,178` (5.18) | `213,94,0` (3.86) | `0,158,115` (3.42) | `204,121,167` (3.06) |
| `classic` | `0,77,152` (8.35) | `212,34,36` (5.18) | `0,0,0` (21.00) | `142,142,142` (3.27) |
| `gray` | `0,0,0` (21.00) | `48,48,48` (13.19) | `93,93,93` (6.58) | `142,142,142` (3.27) |
| `blues` | `0,48,100` (13.06) | `0,77,152` (8.35) | `4,107,208` (5.22) | `42,142,254` (3.28) |
| `reds` | `107,0,6` (12.90) | `160,2,15` (8.36) | `212,34,36` (5.18) | `253,80,72` (3.27) |
| `oranges` | `80,37,0` (13.07) | `123,61,3` (8.36) | `168,87,13` (5.20) | `218,114,14` (3.28) |
| `greens` | `0,57,9` (13.21) | `0,92,20` (8.26) | `8,126,34` (5.22) | `8,164,46` (3.30) |
| `purples` | `76,3,121` (13.15) | `114,29,175` (8.36) | `146,70,212` (5.18) | `180,106,250` (3.29) |

The name of a color is the style and the number, `reds2` or `standard4`. In the five color families the same step has the same lightness in every family, which is why the contrasts of a column agree. The dark steps of `oranges` are browns, because an orange that is dark is a brown.

**Which of them go together.** In `standard` and in `classic` every pair stays apart for readers with any of the three kinds of color vision deficiency, and the four colors print as four different grays. `bright` has one weak pair, its green and its pink for readers with deuteranopia, and its vermilion, green and pink print as nearly the same gray. Two colors from different families go together when they are two or more steps apart, such as `reds1` beside `greens3` or `blues4`, or `gray4` beside `purples2`. The same step of two color families prints as the same gray. Of such pairs, blue or purple beside red, orange or green can still be told apart by readers with a red-green deficiency, and red, orange and green beside each other, or blue beside purple, cannot.

**Colors that are too light.** No yellow, cyan, light green, pink or light gray reaches 3 to 1 on white, so none of them can be a line, a mark or text. A yellow that is dark enough is an olive or a brown, which is why the template has no yellow. These are the color names that LaTeX brings, with their contrast with white:

| On the white page | Color names of LaTeX |
| --- | --- |
| Text, lines, marks and fills | `black` (21.00), `darkgray` (10.40), `violet` (9.46), `blue` (8.59), `purple` (6.37), `teal` (4.80) |
| Lines, marks and fills, but no text below 18 points | `olive` (4.22), `red` (3.99), `gray` (3.97), `brown` (3.30), `magenta` (3.13) |
| A fill with a dark outline only | `orange` (2.52), `lightgray` (1.83), `pink` (1.55), `green` (1.37), `cyan` (1.25), `lime` (1.19), `yellow` (1.07) |

The default colors of plotting programs are often lighter than that. Of the ten default colors of Matplotlib, the orange, the pink, the olive and the cyan are below 3 to 1, so a plot from a program needs its colors set, as `tools/make_example_figures.py` does.

**Measuring a color of your own.** `tools/check_colors.py` needs Python and nothing else:

```
python3 tools/check_colors.py                          # every style of thesis-setup.tex
python3 tools/check_colors.py "200,30,30"              # one color: its contrast and what it can be
python3 tools/check_colors.py "#1f77b4" teal reds3     # several colors: can they stand side by side?
python3 tools/check_colors.py --on "blues2!40" dInk    # a color on a tinted fill instead of the white page
```

A color is three numbers, a web code, a name from `thesis-setup.tex`, a color name of LaTeX, or a mix such as `blues2!40`, and it goes in quotation marks when it holds a comma or a number sign. The word `gray` is a style of the template and a color name of LaTeX, and alone it shows both. On Windows the command starts with `py tools\check_colors.py`. For each color the script prints the contrast and what the color can be. For several colors it also prints how far apart each pair is with full color vision, with protanopia, deuteranopia and tritanopia, and in a black-and-white print. FAIL marks a color that is too light for lines, and two colors that look alike: the third command above reports that the blue `#1f77b4` and `teal` do. NOTE marks a weak pair and two colors that print as the same gray, where the dash pattern, the mark or the fill pattern has to carry the difference. The limits for telling colors apart are the rule of thumb of this template and are written at the top of the script.

**A style of your own** is four `\definecolor` lines in `thesis-setup.tex`, beside the others, with the names `mine1` to `mine4`. Measure it with `python3 tools/check_colors.py mine`, then write `mine` in `\thesiscolors` or in `color style`. Figure 8.32 lists the new style when its name is added to the list in `examples/figures/color-list.tex`.

**In a paper for IEEE** the print decides. IEEE shows color figures online and prints them in gray unless the authors pay for color, so every figure has to be readable in gray. [ieee/README.md](ieee/README.md) has the details.

### Formulas, statements and proofs

`thesis-setup.tex` declares `theorem`, `proposition`, `lemma` and `corollary`, set in italics, and `definition`, `assumption`, `example` and `remark`, set upright. A `proof` follows the statement it proves. The eight kinds of statement share one counter in each chapter, so that Definition 5.1 is followed by Lemma 5.2 and a statement is easy to find. Because of the shared counter, name the kind when you label a statement, `\label[lemma]{lem:name}`, so that `\cref{lem:name}` prints "Lemma", and end that line with a percent sign, as the examples do.

`thesis-macros.tex` starts with notation for linear algebra, optimization and machine learning: `\vect{x}` and `\mat{A}` for bold vectors and matrices, `\transpose`, `\norm{...}`, `\abs{...}`, `\inner{x}{y}`, `\R`, `\grad`, `\argmin`, `\argmax` and `\E`. Change a definition there and every formula follows.

By itself, every formula is tagged with MathML and with its LaTeX source as alt text. Where the source would not help a listener, give the formula words: `\mathalt{words}{formula}`. The examples do this for every displayed formula.

### The examples

Each file in `examples/` is one complete figure, table or block with comments that say how to adapt it. A chapter includes it with `\input`, so the example PDF shows all of them. The numbers below are those of the example PDF.

**Diagrams**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Timeline | `figures/timeline.tex` | Figure 2.1 |
| Photograph, screenshot or scan from a file | `figures/image-from-file.tex` | Figure 2.2 |
| Illustration of a calculation (one entry of a matrix product) | `figures/calculation-illustration.tex` | Figure 2.3 |
| Architecture diagram | `figures/architecture-diagram.tex` | Figure 4.1 |
| Pipeline | `figures/pipeline-diagram.tex` | Figure 4.2 |
| Sequence diagram | `figures/sequence-diagram.tex` | Figure 4.3 |
| State diagram | `figures/state-diagram.tex` | Figure 4.4 |
| Two panels in one figure | `figures/two-panel-diagram.tex` | Figure 4.5 |
| Byte layout of a message or a record | `figures/byte-layout.tex` | Figure 4.6 |
| Tree | `figures/tree-diagram.tex` | Figure 4.7 |
| Graph with weighted edges | `figures/graph-diagram.tex` | Figure 4.8 |
| Flowchart | `figures/flowchart.tex` | Figure 4.9 |
| Small neural network | `figures/network-diagram.tex` | Figure 4.10 |
| How the results of a chapter depend on each other | `figures/proof-dependencies.tex` | Figure 5.1 |

**Geometry in two and three dimensions**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Vectors in the plane: addition and projection | `figures/vectors-2d.tex` | Figure 2.4 |
| A matrix as a map of the plane | `figures/linear-map.tex` | Figure 2.5 |
| Plane in space with its normal vector | `figures/plane-3d.tex` | Figure 2.6 |
| Plot of a function | `figures/function-plot.tex` | Figure 3.1 |
| Surface of a function of two variables | `figures/surface-plot.tex` | Figure 3.3 |
| Separating line with its margin (a linear classifier) | `figures/separating-line.tex` | Figure 3.4 |
| Kernel trick: points in the plane lifted into space | `figures/kernel-trick.tex` | Figure 4.11 |
| Contour lines with the path of an iterative method | `figures/contour-descent.tex` | Figure 5.2 |

**Rates of change**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Rate of change of a function: a secant and a tangent | `figures/tangent-and-secant.tex` | Figure 3.2 |
| Rates of convergence on a logarithmic axis | `figures/convergence-rates.tex` | Figure 5.3 |
| Step chart: a quantity that changes in jumps | `figures/step-chart.tex` | Figure 8.16 |
| A quantity and its rate of change, one above the other | `figures/value-and-rate-chart.tex` | Figure 8.17 |
| Change in percent from one period to the next | `figures/growth-rate-chart.tex` | Figure 8.18 |

**Comparisons and parts of a whole**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Bar chart | `figures/bar-chart.tex` | Figure 8.1 |
| Grouped bars with error bars | `figures/bar-chart-error-bars.tex` | Figure 8.2 |
| Horizontal bars | `figures/horizontal-bar-chart.tex` | Figure 8.3 |
| Estimates with their intervals | `figures/dot-plot-intervals.tex` | Figure 8.4 |
| Before and after, joined | `figures/paired-dot-chart.tex` | Figure 8.5 |
| Stacked bars | `figures/stacked-bar-chart.tex` | Figure 8.6 |
| Pie chart | `figures/pie-chart.tex` | Figure 8.7 |
| Stacked areas over time | `figures/stacked-area-chart.tex` | Figure 8.8 |
| Radar chart | `figures/radar-chart.tex` | Figure 8.29 |
| Answers to a survey on a five-point scale | `figures/likert-chart.tex` | Figure 8.30 |

**Lines and trends**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Line chart | `figures/line-chart.tex` | Figure 8.9 |
| One line in color among gray ones | `figures/highlight-chart.tex` | Figure 8.10 |
| Series that have an order, in shades of one color | `figures/ordered-series-chart.tex` | Figure 8.11 |
| Logarithmic axes, data read from a CSV file | `figures/log-scale-chart.tex` | Figure 8.12 |
| Lines with a shaded band (mean and spread of several runs) | `figures/line-chart-with-band.tex` | Figure 8.13 |
| Two charts with a shared axis | `figures/two-panel-chart.tex` | Figure 8.14 |
| Two quantities with different units on two axes | `figures/two-axis-chart.tex` | Figure 8.15 |

**Distributions and relations**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Histogram | `figures/histogram.tex` | Figure 8.19 |
| Cumulative distribution | `figures/cdf-chart.tex` | Figure 8.20 |
| Box plots | `figures/box-plot.tex` | Figure 8.21 |
| Scatter plot with a fitted line | `figures/scatter-plot.tex` | Figure 8.22 |
| Scatter plot with groups | `figures/scatter-plot-groups.tex` | Figure 8.23 |
| Bubble chart | `figures/bubble-chart.tex` | Figure 8.24 |

**Heat maps and other figures of machine learning**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Heat map with a color scale (a grid of hyperparameters) | `figures/heat-map-color-scale.tex` | Figure 7.1 |
| Correlation matrix (values on both sides of zero) | `figures/correlation-matrix.tex` | Figure 8.25 |
| Heat map with numbers (a confusion matrix) | `figures/heat-map.tex` | Figure 8.26 |
| ROC curve of two classifiers | `figures/roc-curve.tex` | Figure 8.27 |
| Heat map without numbers (attention weights) | `figures/attention-map.tex` | Figure 8.28 |

**Colors, plots from programs, placeholders**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| The nine color styles side by side | `figures/color-styles.tex` | Figure 8.31 |
| Every color of the template with its values and its contrast | `figures/color-list.tex` | Figure 8.32 |
| Plot made by a program (Python, R, MATLAB) | `figures/plot-from-script.tex` | Figure 8.33 |
| Placeholder for a figure that waits for a result | `figures/pending-figure.tex` | Figure 8.34 |

**Tables**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Running times in O-notation (formulas in cells) | `tables/complexity-table.tex` | Table 5.1 |
| Basic table | `tables/basic-table.tex` | Table 6.1 |
| Description of the data sets | `tables/dataset-table.tex` | Table 7.1 |
| Setup of the experiments | `tables/setup-table.tex` | Table 7.2 |
| Hyperparameters: what was searched and what was chosen | `tables/hyperparameter-table.tex` | Table 7.3 |
| Table with notes under it | `tables/table-with-notes.tex` | Table 7.4 |
| Results with mean and standard deviation | `tables/results-table.tex` | Table 8.1 |
| Grouped columns, two header rows | `tables/grouped-columns-table.tex` | Table 8.2 |
| Ablation: which parts of a method are switched on | `tables/ablation-table.tex` | Table 8.3 |
| Comparison of related approaches | `tables/comparison-table.tex` | Table 9.1 |
| Long table over several pages | `tables/long-table.tex` | Table A.1 |

**Equations, statements and proofs**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Vectors and matrices, and a derivation in steps | `other/equations-linear-algebra.tex` | Equations 2.1 to 2.3 |
| Numbered equations, aligned equations, cases | `other/equations.tex` | Equations 3.1 to 3.4 |
| Optimization problem with constraints | `other/optimization-problem.tex` | Equation 3.6 |
| Definition, lemma, theorem and their proofs | `other/theorem-and-proof.tex` | Definition 5.1 to Theorem 5.3 |
| Proof by induction, and a corollary | `other/proof-by-induction.tex` | Definition 5.4 to Corollary 5.6 |
| Lower bound proved by contradiction | `other/proof-by-contradiction.tex` | Theorem 5.7 and Remark 5.8 |
| Proof by cases, and a corollary for vectors | `other/proof-by-cases.tex` | Definition 5.9 to Corollary 5.11 |
| A chain of results: definitions, two lemmas, a theorem, a corollary, an example and a remark | `other/convergence-theorem.tex` | Definition 5.12 to Remark 5.19 |
| Definitions of measures | `other/equations-metrics.tex` | Equations 7.1 and 7.2 |

**Pseudocode and code**

| Kind | File in `examples/` | In the example PDF |
| --- | --- | --- |
| Pseudocode of the procedure that the flowchart shows | `other/pseudocode-routing.tex` | Algorithm 4.1 |
| Pseudocode with a loop and a search | `other/pseudocode.tex` | Algorithm 4.2 |
| Pseudocode of a training loop | `other/pseudocode-training.tex` | Algorithm 4.3 |
| Code listing | `other/code-listing.tex` | Listing 6.1 |

All numbers in the examples are made up, and the captions say so. `tools/make_example_data.py` wrote the CSV files in `data/`, and `tools/make_example_figures.py` drew `figures/example-plot.pdf` and `figures/example-image.png`.

## A paper in IEEE journal format

The folder [`ieee/`](ieee/) holds one example article in the two-column format of the IEEE journals, the place to start when work from a thesis becomes a paper. Like the thesis template it is placeholder text with an example of each kind: figures in one column and across the page, tables, numbered formulas, pseudocode, a theorem with its proof, an appendix, references and biographies. [ieee/README.md](ieee/README.md) is its guide.

| | IEEE journals | IEEE Access |
| --- | --- | --- |
| File to open | [`ieee/paper-journal.tex`](ieee/paper-journal.tex) | [`ieee/paper-access.tex`](ieee/paper-access.tex) |
| Class | `IEEEtran`, the class of the IEEE Transactions and Journals, which is part of TeX Live and MiKTeX | `ieeeaccess`, which IEEE hands out with its template for that journal |
| Example PDF | [docs/example-ieee-journal.pdf](docs/example-ieee-journal.pdf), five pages | None in the repository |

Three things differ from the thesis.

1. **A paper is not a thesis.** The Library's requirements do not apply to it, a paper in this format does not meet them, and it cannot be handed in to the Library in place of the thesis. What applies is what IEEE and the journal ask for. `ieee/README.md` lists that with the pages where IEEE says so, and `tools/check_paper.py` checks the points that can be measured: the width, the fonts and the type of every figure, the resolution of images, the length of the abstract, the captions, and how the text refers to figures, tables and formulas.
2. **It builds with pdfLaTeX.** In a terminal in `ieee/`, `latexmk` builds the paper in a few seconds. Each figure is a small LaTeX file of its own that builds a PDF of exactly the width of an IEEE column (3.5 in) or page (7.16 in), with the colors and styles of the thesis template, so a figure can move between the thesis and the paper.
3. **IEEE's files for IEEE Access are not in this repository.** The class, the fonts and the logo of that journal come with IEEE's template, which states no license that allows passing them on. Download the template from IEEE, copy its files into `ieee/`, and the same `latexmk` builds that paper as well. The paper in the class IEEEtran needs none of them.

If you do not write a paper, delete the folder `ieee/` and the files `check_paper.py`, `selftest_paper.py`, `make_ieee.py`, `ieee-paper.tex` and `ieee-figure-setup.tex` in `tools/`. The automated build then has nothing to do for the paper.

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
| Colors with adequate contrast to their background | Text in two dark colors, nine color styles for charts and diagrams in which every color reaches 3 to 1 on white, and pale tints behind text. [Which colors can be used](#which-colors-can-be-used) has the list. | The checker compares the color of every piece of text with what is drawn behind it. `tools/check_colors.py` measures the colors of the styles and colors of your own. |

Single-spaced by design are captions, footnotes, tables, code, pseudocode, the entries of the bibliography and the table of contents. That is the custom in most theses, and the Library's page lists no exceptions to double spacing, so ask your advisor or the Library if in doubt. To double-space the bibliography, delete the line that the comment in `thesis.tex` points to. If your committee wants the wider double spacing of Microsoft Word (27.6 points for Times New Roman), replace `\doublespacing` in `thesis-setup.tex` by `\setstretch{1.9}`.

## What you have to do for accessibility

The template tags the structure. The content is yours, and these rules keep it accessible.

1. Give every picture alt text: `alt={...}` on every `tikzpicture` and every `\includegraphics`. Say what the picture shows and give the numbers a reader needs. A `tikzpicture` without `alt` produces no warning and disappears from the tags.
2. Type tables as tables and code as text. A screenshot of a table or of code cannot be read aloud or searched.
3. Use `itemize`, `enumerate` and `description` for lists. Never type a dash or a number at the start of a line to make one.
4. Use `\chapter`, `\section`, `\subsection` in order, and never bold text in place of a heading.
5. Tell lines and bars apart by pattern or shape as well as by color. The chart styles `series a` to `series d` and `bars a` to `bars d` do this.
6. Draw lines, marks and fills in the colors `dFirst` to `dFourth`, and set text in `dInk` or `dGray`. Behind text, use a tint of 40 percent or less, such as `dFirst!12`.
7. Give a formula alt text in words where its LaTeX source would not help a listener: `\mathalt{words}{formula}`.

Some packages do not work with tagging. These were tested with the two LaTeX releases the template supports, and the template has a replacement for each.

| Package | LaTeX of TeX Live 2025 | LaTeX of TeX Live 2026 | Use instead |
| --- | --- | --- | --- |
| `titlesec` | Section headings lose their heading tag. | `\titleformat` is ignored, with a warning. | `\thesisheadings`, or the heading block in `thesis-setup.tex` |
| `subcaption` | The captions of the panels are tagged as plain paragraphs. | The same. | One picture with panels labeled (a) and (b), as in the two-panel examples |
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

The checker measures the PDF itself, so it does not depend on how the PDF was made, and it reads the PDF of the one-file version in the same way. It reports every point of the table above as PASS or FAIL, adds a NOTE where a person has to look or decide, and ends with exit code 1 when a point fails. With `--final` it also fails on placeholders in square brackets, star notes and blanks. It reads the `.log` file beside the PDF and reports undefined references, missing characters and lines that stick out of the text area.

The checker cannot judge whether an alt text describes its picture well, whether the reading order makes sense, or whether the names on the approval page are right. It lists these at the end of its report.

[veraPDF](https://verapdf.org) validates the tags against the PDF/UA-2 standard rule by rule, and the automated build runs it after the checker. With Docker:

```
docker run --rm -v "$PWD:/data" verapdf/cli:v1.28.2 --flavour ua2 --format text --verbose thesis.pdf
```

The two tools test different things. veraPDF passes a PDF in which a picture has no alt text or a table has no header cells, because LaTeX then leaves the picture out of the tags and a table without header cells is still valid. The checker fails both.

`.venv/bin/python tools/selftest.py` is for people who change the template or the checker. It builds copies of the template with one fault each, such as margins of 0.9 inch, 11-point type, a diagram without alt text or a list typed by hand, and confirms that the checker fails every copy for the right reason.

Tested on December 11, 2026, on Linux. The example thesis was built with TeX Live 2026 (LaTeX 2026-11-01) and with TeX Live 2025 (LaTeX 2025-11-01), and on each of them with both values of `\thesisheadings`, with each of the three typeface choices and with each of the nine color styles. The one-file version was built on both as well. Every one of these PDFs passes all 31 points of the checker, and veraPDF 1.28.2 reports it compliant with PDF/UA-2. In the self-test of the checker, all 23 cases behaved as they should. `tools/check_colors.py` passes each of the nine styles. These builds are set in the free stand-ins for the three typefaces (see Typefaces below).

On fresh macOS, Windows and Ubuntu machines of GitHub, the example thesis was built on the same day after an installation by the steps of [INSTALL.md](INSTALL.md): with TeX Live on each, with MiKTeX on Windows and with the TeX Live of Ubuntu 26.04, and with the three typeface choices on every one. Each of these PDFs passes every point of the checker, 31 of them and one more where the named typeface is installed, and veraPDF. The Windows builds are set in Times New Roman, Arial and Calibri, and the macOS builds in Times New Roman, Arial and Carlito (a Mac has no Calibri). The table at the end of that page has the details. Overleaf and the editors were not tested.

## Before you hand in

1. Build the final PDF on a computer that has the typeface you chose. Windows comes with all three, and macOS with Times New Roman and Arial. Where the typeface is missing, as in the automated build, a free stand-in takes its place and the checker says so in a NOTE.
2. Run the checker with `--final` and resolve every FAIL. Read every NOTE.
3. Read the alt texts once more, and listen to a few pages with a screen reader.
4. Check the names, roles and departments on the approval page with your advisor.
5. Sign the SOAR Thesis Release Form and scan it as a separate PDF. The signatures go on that form and not into the thesis.
6. Send both PDFs to thesis@library.newpaltz.edu before the deadline on the Library's page.

The Library asks students to seek departmental guidance on accessibility and cannot repair a PDF itself.

## Typefaces

| `\thesisfont` | Used when installed | Otherwise | Formulas |
| --- | --- | --- | --- |
| `times` | Times New Roman | TeX Gyre Termes | TeX Gyre Termes Math |
| `arial` | Arial | Arimo, then TeX Gyre Heros | Lete Sans Math |
| `calibri` | Calibri | Carlito | Lete Sans Math |

The free typefaces come with TeX Live. Arimo and Carlito have the letter widths of Arial and Calibri, and TeX Gyre Termes is close to Times New Roman, so only a few line breaks and page breaks move when the named typeface replaces its stand-in. Check the page breaks once more in that final build. Code is set in Latin Modern Mono.

Lete Sans Math is a sans-serif math font drawn from Lato, the typeface that Carlito comes from as well, and it is scaled so that its small letters are as tall as those of the text. No math font has every symbol. Of the 2,448 symbols that the package `unicode-math` names, Lete Sans Math lacks about 110, mainly the small script letters, and TeX Gyre Termes Math about 790, mainly seldom-used operators, relations and arrows. When a formula uses a symbol that its font lacks, LaTeX leaves a blank in the PDF and writes a line to the log, and the checker names the symbol.

## When something goes wrong

- **The build stops with "This template needs LuaLaTeX".** pdfLaTeX or XeLaTeX ran the file. Build `thesis.tex` with `latexmk` and the one-file version with `latexmk -lualatex thesis-onefile.tex`, or choose LuaLaTeX in your editor or in the project settings on Overleaf.
- **The build stops with "This template needs LaTeX 2025-11-01 or later".** The LaTeX installation is too old. Install TeX Live 2026 as [INSTALL.md](INSTALL.md) describes, or choose TeX Live 2026 in the project settings on Overleaf.
- **`latexmk` or `lualatex` is not found, or a package or a font is missing.** Run `python3 tools/check_setup.py`. It names what is missing and prints the command that installs it.
- **`latexmk` ends with "Maximum runs of lualatex reached without getting stable files".** Run it once more. A first build takes five runs of LuaLaTeX with LaTeX 2025-11-01, and five is where `latexmk` gives up unless it is told otherwise. The file `latexmkrc` of the full template allows eight. The one-file version has no such file beside it; it came out stable in five runs in the tests.
- **"Infinite glue shrinkage found in box being split" in the log.** LaTeX 2025-11-01 raises this report itself where a long table crosses a page, and carries on. TeX Live 2025, the TeX Live of Ubuntu 26.04 and MacTeX-2026 before its first update print it. The page is not affected, the checker lists it as a NOTE, and LaTeX 2026-11-01 no longer prints it.
- **The build stops with "The structure Sect can not be closed" or "para hooks differ".** The tags are out of balance. If the log shows another error before this one, fix that one first. If it shows none, something that was added last ends a paragraph or a group in a way the tagging code does not expect: take it out, and build again after `latexmk -C`.
- **The checker reports that the heading settings do not fit the LaTeX release, or the log holds "Unknown template key".** The department style sets LaTeX's heading code, which is still under development, and a release newer than the tested ones has renamed a setting. Set `\thesisheadings` to `plain` in `thesis.tex`, or build with TeX Live 2026.
- **The automated build should use another TeX Live.** It uses TeX Live 2026, the release the template was tested with, so that a thesis builds the same way for as long as it is written. The image names are at the top of `.github/workflows/build.yml`.
- **A picture is missing from the tags.** It has no `alt={...}`. The checker reports the page.
- **A symbol is missing from a formula.** The font of the formulas does not have it, LaTeX leaves a blank in its place, and the checker names the symbol. Use another symbol, or take that one from another font with the two lines that the comment above `\thesissansmath` in `thesis-setup.tex` gives.
- **Builds are slow.** Set `tagging = off` in `\DocumentMetadata` while you write, and back to `on` before you check and hand in. One run over the full example takes about 28 seconds with tagging and about 16 seconds without it.
- **A checker of your department only accepts PDF/UA-1.** The comment above `\DocumentMetadata` in `thesis.tex` says what to change.
- **A fix does not seem to arrive in the PDF.** Delete the auxiliary files with `latexmk -C` and build again.

## License

The template is under the MIT License, see [LICENSE](LICENSE). The thesis you write with it is yours, and it does not have to mention the template. The logo in `figures/newpaltz-logo.png` belongs to SUNY New Paltz and is not covered by the license. IEEE's class, fonts and logo for IEEE Access are not part of this repository. The class IEEEtran, which `ieee/paper-journal.tex` uses, comes with TeX Live and MiKTeX under the LaTeX Project Public License.

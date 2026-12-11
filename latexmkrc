# Settings for latexmk. With this file, the command
#     latexmk
# in this folder builds thesis.pdf: it runs LuaLaTeX and BibTeX as often
# as the cross-references need. INSTALL.md has the details.

# Build with LuaLaTeX. pdfLaTeX and XeLaTeX cannot build this template.
$pdf_mode = 4;

# The file to build when the command names none.
@default_files = ('thesis.tex');

# Stop at the first error, print it as file:line: message, and never wait
# for an answer at a "?" prompt.
$lualatex = 'lualatex -interaction=nonstopmode -halt-on-error -file-line-error %O %S';

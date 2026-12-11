#!/usr/bin/env python3
"""List every star note of the thesis with its page number.

    python3 tools/notes.py thesis.aux             print the list
    python3 tools/notes.py thesis.aux > NOTES.md  keep it as a file

A note is text that still has to be written, confirmed or replaced. The
commands \\fixnote, \\waiting and \\pendingfigure print it in the PDF with a
star (*) in front and write one line \\thesisnote{page}{text} to thesis.aux
when the thesis is built. This script reads those lines, so the list is
always the list of the last build. Needs Python 3 and nothing else.
"""
import re
import sys


def read_group(s, i):
    """Return (content, index after the closing brace) for the group that starts at s[i] == '{'."""
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError("unbalanced braces in the .aux file")


def clean(text):
    text = re.sub(r"\\(?:code|nolinkurl|texttt|url)\s*\{([^{}]*)\}", r"`\1`", text)
    text = re.sub(r"\\[cC]ref\s*\{([^{}]*)\}", r"[\1]", text)
    text = re.sub(r"\\blank\b\s*(?:\{\})?", "_____", text)
    text = text.replace("\\,", " ").replace("~", " ")
    return re.sub(r"\s+", " ", text).strip()


def main(path):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        s = open(path, encoding="utf-8", errors="replace").read()
    except OSError as error:
        sys.exit(f"{path} cannot be read ({error.strerror}). Build the thesis first: latexmk")
    notes = []
    for m in re.finditer(r"\\thesisnote\s*\{", s):
        page, i = read_group(s, m.end() - 1)
        text, _ = read_group(s, i)
        notes.append((page.strip(), clean(text)))
    waiting = [n for n in notes if n[1].startswith("Waiting for")]
    other = [n for n in notes if not n[1].startswith("Waiting for")]
    print("# Star notes in the thesis")
    print()
    if not notes:
        print("None. Every note has been resolved.")
        return
    print(f"{len(notes)} notes. Each one is printed in the PDF with a star (*) in front of it. "
          "To resolve a note, do what it says and delete its command from the source.")
    for title, group in (("Waiting for a result", waiting), ("To write or to fix", other)):
        if group:
            print()
            print(f"## {title} ({len(group)})")
            print()
            for page, text in group:
                print(f"- p. {page}: {text}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "thesis.aux")

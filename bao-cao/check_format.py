"""Check the IT5440 layout rules that can be verified from the LaTeX source.

Rules: at most four heading levels (no \\paragraph headings); every group of
subsections (or subsubsections) has at least two members; build log has no
errors or undefined references/citations.
Usage: python3 check_format.py   (after latexmk -xelatex main.tex)
"""
import re
import sys
from pathlib import Path

LEVELS = ["chapter", "section", "subsection", "subsubsection"]
root = Path(__file__).parent
problems = []

main = (root / "main.tex").read_text()
files = [root / (m + ".tex") for m in re.findall(r"\\input\{(chuong/[^}]+)\}", main)]
for f in files:
    text = f.read_text()
    if re.search(r"\\(sub)?paragraph\{", text):
        problems.append(f"{f.name}: heading below subsubsection")
    heads = [(m.group(1), m.group(2)) for m in re.finditer(r"\\(chapter|section|subsection|subsubsection)\*?\{([^}]*)\}", text)]
    for depth in (2, 3):
        parent, child = LEVELS[depth - 1], LEVELS[depth]
        count, current = 0, None
        for kind, title in heads + [("chapter", "END")]:
            if LEVELS.index(kind) <= depth - 1:
                if count == 1:
                    problems.append(f"{f.name}: only one {child} under {parent} '{current}'")
                count, current = 0, title
            elif kind == child:
                count += 1

log = root / "main.log"
if log.exists():
    s = log.read_text(errors="ignore")
    n_err = len(re.findall(r"^!", s, re.M))
    n_undef = len(re.findall(r"(Reference|Citation) .* undefined", s))
    if n_err or n_undef:
        problems.append(f"main.log: errors={n_err} undefined={n_undef}")
else:
    print("SKIP build-log check: main.log not found (run latexmk -xelatex main.tex first)")

for p in problems:
    print("FAIL", p)
print("OK" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)

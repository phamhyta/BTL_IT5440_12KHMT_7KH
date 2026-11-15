#!/usr/bin/env bash
# Build the main paper, then the supplement (which reads the main paper's .aux through
# xr-hyper), each with a full bibtex cycle. Usage: paper/build.sh (from any directory)
# Exits 1 if a PDF is missing or any build reports errors or undefined refs/cites.
set -u
cd "$(dirname "$0")/tex"
build() {
  rm -f "$1.aux" "$1.bbl" "$1.pdf"
  pdflatex -interaction=nonstopmode "$1.tex" >/dev/null 2>&1
  bibtex "$1" >/dev/null 2>&1
  pdflatex -interaction=nonstopmode "$1.tex" >/dev/null 2>&1
  # A first pass without a .bbl can stop short of writing every \citation (seen when floats
  # move across pages), so run bibtex again on the complete .aux before the final passes.
  bibtex "$1" >/dev/null 2>&1
  for _ in 1 2 3; do pdflatex -interaction=nonstopmode "$1.tex" >/dev/null 2>&1; done
  local pages errs refs cites
  pages="$(pdfinfo "$1.pdf" 2>/dev/null | awk '/Pages/{print $2}')"
  errs="$(grep -c '^!' "$1.log" 2>/dev/null)"; errs="${errs:-0}"
  refs="$(grep -c 'Reference .* undefined' "$1.log" 2>/dev/null)"; refs="${refs:-0}"
  cites="$(grep -c 'Citation .* undefined' "$1.log" 2>/dev/null)"; cites="${cites:-0}"
  printf "%-16s pages=%-3s errors=%s undefined-refs=%s undefined-cites=%s\n" "$1" \
    "$pages" "$errs" "$refs" "$cites"
  if [ ! -s "$1.pdf" ] || [ "$errs" -gt 0 ] || [ "$refs" -gt 0 ] || [ "$cites" -gt 0 ]; then
    status=1
  fi
}
status=0
build main_specmirror
build supplement
exit "$status"

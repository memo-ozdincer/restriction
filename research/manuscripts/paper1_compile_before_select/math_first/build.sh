#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 make_figures.py
pandoc manuscript.md -s -f markdown+tex_math_dollars-smart -t latex --number-sections \
  -V 'mainfont=STIX Two Text' -V 'geometry:margin=0.88in' -V fontsize=11pt \
  -V colorlinks=true -H ../../math/symbols.tex -H layout.tex -o manuscript.tex
latexmk -xelatex -interaction=nonstopmode -halt-on-error manuscript.tex

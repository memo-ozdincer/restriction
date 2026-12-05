#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for paper in paper1a_cnot paper1b_routing; do
    pandoc "$paper/manuscript.md" -f markdown+tex_math_dollars-smart \
        -V 'mainfont=STIX Two Text' -V 'geometry:margin=0.94in' -V fontsize=11pt \
        -V colorlinks=true -H symbols.tex --pdf-engine=xelatex -o "$paper/manuscript.pdf"
done

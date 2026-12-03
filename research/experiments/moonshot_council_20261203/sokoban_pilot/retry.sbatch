#!/bin/bash -l
#SBATCH --job-name=sokoban-frame-audit
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:35:00
set -euo pipefail
module load go/1.26.10
module load scipy-stack/2026a
export GOTOOLCHAIN=go1.27.3
export GOCACHE="$PWD/gocache"
mkdir -p "$GOCACHE"
hostname;date --iso-8601=seconds;go version;sha256sum source.tar.gz prepare.py run.py panel.json sweep.sbatch
mkdir src; tar xf source.tar.gz -C src
(cd src && go build -o ../soksolv . && go build -o ../checksol ./cmd/verify)
sha256sum soksolv checksol
# Smoke on known trivial legal board, also check independent verifier.
cat > smoke.xsb <<'EOF'
#####
#@$.#
#####
EOF
./soksolv -t 5 -procs 2 -mem 512 smoke.xsb 1 > smoke.json
python - <<'PY'
import json
from run import replay
j=json.load(open('smoke.json'));assert j['solved'] and replay(open('smoke.xsb').read().splitlines(),j['solution'])[0]
print('build and exact smoke passed')
PY
python run.py 
sha256sum results.json > results.sha256

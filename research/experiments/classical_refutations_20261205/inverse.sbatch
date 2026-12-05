#!/bin/bash -l
#SBATCH --job-name=ab-inverse5
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -eu
hostname
date -Is
sha256sum -c cluster-input.sha256
g++ -O3 -std=c++17 gold_search.cpp -o gold-search
python3 inverse_cluster.py > inverse-shards.jsonl
date -Is

#!/bin/bash
#SBATCH --job-name=lit-finalruns
#SBATCH --partition=normal
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/users/%u/literature-search-agent/logs/%x-%j.out
# Sonnet held-out, T=0.7 repeats and CLEF lenient tables (no API spend).
set -euo pipefail
cd ~/literature-search-agent
/scratch/users/$USER/literature-search-agent/envs/ml/bin/python scripts/final_runs.py analysis/scale

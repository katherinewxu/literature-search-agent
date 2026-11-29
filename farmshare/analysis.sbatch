#!/bin/bash
#SBATCH --job-name=lit-analysis
#SBATCH --partition=normal
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/users/%u/literature-search-agent/logs/%x-%j.out
# Run an offline analysis script: SCRIPT=name [OUT=scale] (no API spend).
set -euo pipefail
cd ~/literature-search-agent
/scratch/users/$USER/literature-search-agent/envs/ml/bin/python scripts/${SCRIPT:?}.py analysis/${OUT:-scale}

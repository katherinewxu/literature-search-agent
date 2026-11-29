#!/bin/bash
#SBATCH --job-name=lit-tarstop
#SBATCH --partition=normal
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/users/%u/literature-search-agent/logs/%x-%j.out
# TAR stopping baselines vs our rule (offline, no API spend).
set -euo pipefail
cd ~/literature-search-agent
/scratch/users/$USER/literature-search-agent/envs/ml/bin/python scripts/tar_stopping.py analysis/scale

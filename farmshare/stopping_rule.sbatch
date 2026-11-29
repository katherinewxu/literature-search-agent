#!/bin/bash
#SBATCH --job-name=lit-rule
#SBATCH --partition=normal
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/users/%u/literature-search-agent/logs/%x-%j.out
# Cross-model stopping rule: tune on train40, test on transfer+eval (no API spend).
set -euo pipefail
cd ~/literature-search-agent
/scratch/users/$USER/literature-search-agent/envs/ml/bin/python scripts/stopping_rule.py analysis/scale

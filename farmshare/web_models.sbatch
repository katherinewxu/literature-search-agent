#!/bin/bash
#SBATCH --job-name=lit-webmodels
#SBATCH --partition=normal
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/users/%u/literature-search-agent/logs/%x-%j.out
# Live-web stopping ablation tables for DeepSeek and GPT-6 Luna (no API spend).
set -euo pipefail
cd ~/literature-search-agent
/scratch/users/$USER/literature-search-agent/envs/ml/bin/python scripts/web_models.py analysis/scale

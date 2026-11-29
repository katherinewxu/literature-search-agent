#!/bin/bash
#SBATCH --job-name=lit-multi
#SBATCH --partition=normal
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=24:00:00
#SBATCH --output=/scratch/users/%u/literature-search-agent/logs/%x-%j.out
# Run several API-backed matrix configs in order: CONFIGS="a.json b.json" [WORKERS=8].
# Keys are read from ~/.config/litsearch/*.key and never echoed or logged.
set -uo pipefail
: "${CONFIGS:?}"
MODEL_API_KEY="$(tr -d '[:space:]' < "$HOME/.config/litsearch/openrouter.key")"; export MODEL_API_KEY
oa_file="$HOME/.config/litsearch/openalex.key"
if [ -s "$oa_file" ]; then OPENALEX_API_KEY="$(tr -d '[:space:]' < "$oa_file")"; export OPENALEX_API_KEY; fi
cd ~/literature-search-agent
for c in $CONFIGS; do
  echo "== $c $(date -u +%FT%TZ)"
  .venv/bin/litsearch matrix --config "$c" --workers "${WORKERS:-8}" --skip-existing || echo "!! $c failed"
done

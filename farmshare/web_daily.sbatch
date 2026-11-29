#!/bin/bash
#SBATCH --job-name=lit-webdaily
#SBATCH --partition=normal
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --output=/scratch/users/%u/literature-search-agent/logs/%x-%j.out
# Live-web matrices limited by OpenAlex's daily request budget. Runs CONFIGS in order with
# --skip-existing until the budget is exhausted, then resubmits itself for 00:15 UTC tomorrow,
# until every cell exists. CONFIGS="a.json b.json ..." (space-separated, repo-relative).
set -uo pipefail
: "${CONFIGS:?}"
cd ~/literature-search-agent
key_file="$HOME/.config/litsearch/openrouter.key"
MODEL_API_KEY="$(tr -d '[:space:]' < "$key_file")"; export MODEL_API_KEY
oa_file="$HOME/.config/litsearch/openalex.key"
if [ -s "$oa_file" ]; then OPENALEX_API_KEY="$(tr -d '[:space:]' < "$oa_file")"; export OPENALEX_API_KEY; fi
missing=0
for c in $CONFIGS; do
  .venv/bin/litsearch matrix --config "$c" --workers "${WORKERS:-4}" --skip-existing || echo "matrix $c stopped (likely OpenAlex budget)"
  left=$(.venv/bin/python - "$c" <<'PY'
import sys, json
from pathlib import Path
from litsearch.matrix import matrix_cells
cfg, _, cells = matrix_cells(Path(sys.argv[1]))
out = Path(cfg["output_dir"])
n = 0
for c in cells:
    lab = c["agent_config"].get("label", c["agent_config"]["name"])
    n += not (out / f"{c['review_id']}__{lab}__{c['mode']}__b{c['budget']}__r{c['repeat']}.json").exists()
print(n)
PY
)
  echo "$c: $left cells left"
  if [ "$left" -gt 0 ]; then missing=1; break; fi
done
if [ "$missing" = 1 ]; then
  begin=$(date -u -d 'tomorrow 00:15' +%Y-%m-%dT%H:%M:%S)
  TZ=UTC sbatch --begin="$begin" --exclude=barley-03,barley-04,rye-01 --export=ALL,CONFIGS="$CONFIGS" farmshare/web_daily.sbatch
else
  echo "all live-web cells done"
fi

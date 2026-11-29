#!/bin/bash
#SBATCH --job-name=lit-clef
#SBATCH --partition=normal
#SBATCH --cpus-per-task=2
#SBATCH --mem=24G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/users/%u/literature-search-agent/logs/%x-%j.out
# Build the CLEF TAR 2017 closed-graph benchmark (OpenAlex list requests, ~$0.30 of the daily budget).
set -euo pipefail
S=/scratch/users/$USER/literature-search-agent
oa_file="$HOME/.config/litsearch/openalex.key"
if [ -s "$oa_file" ]; then OPENALEX_API_KEY="$(tr -d '[:space:]' < "$oa_file")"; export OPENALEX_API_KEY; fi
R=$S/raw/clef-tar-2017-test
mkdir -p $R/topics $R/qrels
base=https://raw.githubusercontent.com/CLEF-TAR/tar/master/2017-TAR/testing
for t in $(cat ~/literature-search-agent/configs/reviews/clef2017_test_topics.txt); do
  [ -s $R/topics/$t ] || curl -sf -o $R/topics/$t $base/topics/$t
done
[ -s $R/qrels/qrel_content_test.txt ] || curl -sf -o $R/qrels/qrel_content_test.txt $base/qrels/qrel_content_test.txt
cd ~/literature-search-agent
.venv/bin/python scripts/build_clef_tar.py $R $S/cache/openalex-clef $S/data/clef-tar-2017
.venv/bin/litsearch data audit --data $S/data/clef-tar-2017 > $S/data/clef-tar-2017/audit.txt 2>&1 || echo "audit failed (see audit.txt)"

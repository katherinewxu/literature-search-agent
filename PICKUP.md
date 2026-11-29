# Codex continuation handoff

## Latest status (2026-11-28, read this first)

Final report due Fri 2026-12-11 (8 pages, ICLR format); Demo Day Wed 2026-12-09.
- Thesis: agents lose recall to a fixed LLM query list because they stop early and include too
  little, not because their queries are worse. A one-line "use your full budget" prompt fixes much of it.
  Numbers and their sources: `docs/final/paper_plan.md` (latest sections at the bottom).
- Draft report: `docs/final/report/main.tex` (compile: `tectonic -X compile main.tex`). Red `\todo`
  notes mark pending results and things Katherine must check (AI-use disclosure, voice).
- Done: live-web prompt-only (jobs 2035704/5, 32/32). Previously pending: (live-web prompt-only;
  earlier attempts hit the OpenAlex daily budget) and GPU job 2017540 (Qwen3-1.7B no-stop / prompt
  / repeats; queued for days on priority). When done: export (`farmshare/web_refresh.sbatch`), rerun
  `scripts/stopping_ablation.py` and `scripts/ablation_repeats.py` into `analysis/webfp/`, then
  `scripts/stopping_figures.py`, and fill the report's red notes.
- OpenRouter spend $64.26 of the $64.50 cap (user-approved).
- Shell quirk on the laptop: a hook breaks plain `grep` in some pipelines; use `/usr/bin/grep`.

## Status as of 2026-11-05 (superseded)

Midway report and demo video are due Fri 2026-11-06, 11:59pm PT. Public repo:
https://github.com/katherinewxu/literature-search-agent

- Midway report: `docs/midway/` (Overleaf: `docs/midway-overleaf.zip`, preview:
  `docs/midway-preview.pdf`). Submittable as is; lists the GRPO v2 evaluation as still to do.
- Results: `docs/RESULTS.md`; long report: `docs/REPORT.md`, published at
  https://claude.ai/artifact/VXJvpN9pPnQwyUpmeKVmkv. Demo: `demo/v2/` (script `RECORDING.md`).
- Pending on FarmShare: job 1936497 evaluates the GRPO v2 final adapters; output goes to
  `runs/{synergy-v3-grpo2-r5,synergy-v3-open-grpo2-r5,ext-transfer-grpo2-r5}`. Job 1937335 runs
  afterwards and writes `analysis/robust/grpo2.md` under the scratch root (`scripts/grpo2_tables.py`).
- When done: copy that table's outcome into RESULTS, REPORT and the midway report, whichever way
  it comes out, against the pre-stated criteria: precision >= .25 with recall within .02 of the
  v1 GRPO policy, and a GRPO gain beyond seed noise. Then rebuild the zip and preview, and
  republish the long report.
- Needs the user: AI-use disclosure review (delete the red DRAFT line), check six added references
  (LoRA, vLLM, BM25, Wohlin, Qwen3, PaSa), record the video, run the README LLM quick start once.
- OpenRouter spend is about $55 of the $60 cap. Sections below this one are older.

## Mission

Finish the one-week MVP for the budgeted literature-search final project. Work
autonomously: inspect, implement, test, submit FarmShare jobs, diagnose failures,
and iterate. Do not stop merely to present a plan. Ask the user only for credentials
or an irreversible/product-defining decision.

The required deliverable is a leakage-audited real-data benchmark, matched-budget
citation/keyword/hybrid baselines, reproducible traces and summaries, and a replayable
demo. Training is optional and must remain gated until the benchmark package is done.
See `ONE_WEEK_SPRINT.md` for the milestone order.

## Locations and access

- Local repository: `/Users/katherine/literature-search-agent`
- FarmShare login: `kwx04@login.farmshare.stanford.edu`
- Existing SSH control socket: `/tmp/farmshare-litsearch.sock`
- Remote repository: `/home/users/kwx04/literature-search-agent`
- Remote scratch root: `/scratch/users/kwx04/literature-search-agent`
- Remote virtualenv: `/home/users/kwx04/literature-search-agent/.venv`
- FarmShare is Slurm-managed. Do substantial computation in jobs, not on a rice login
  node.

Use the existing connection as follows:

```bash
ssh -S /tmp/farmshare-litsearch.sock \
  kwx04@login.farmshare.stanford.edu '<command>'
```

If that socket no longer exists, the user must establish a new authenticated SSH
connection. Do not request or handle their password.

Sync code without raw data, virtualenvs, or run artifacts:

```bash
cd /Users/katherine/literature-search-agent
rsync -az \
  --exclude .git --exclude .venv --exclude artifacts --exclude runs \
  --exclude __pycache__ --exclude '*.pyc' \
  -e 'ssh -S /tmp/farmshare-litsearch.sock' ./ \
  kwx04@login.farmshare.stanford.edu:~/literature-search-agent/
```

## Current state (2026-10-25, commit c29eb5c+)

Tests: `PYTHONPATH=src python3.12 -m unittest discover -s tests` -> 30/30 (local
`python3` is conda 3.10 and cannot import `StrEnum`; use 3.12). Sync with
`bash farmshare/sync.sh` (stamps `GIT_SHA` so traces record the code version).

### Frozen benchmark: `/scratch/users/kwx04/literature-search-agent/data/synergy-v3`

Built by `farmshare/build_synergy_v3.sh` (Slurm job 1894930). 66,361 papers, 8 reviews,
341 gold, audit `data/synergy-v3-audit.json`: `ok=true`, 0 leakage issues, every gold
study present and visible; one warning (Bos_2018 has 10 gold < 15). Split 4/2/2:
train Meijboom, Leenaars, Brouwer, Bos; dev Hall_2011, Donners; test Muthu, Appenzeller-Herzog.

Decisions baked into v3 (report them in the write-up):

- Reviews: SYNERGY+ renamed `Hall_2012` -> `Hall_2011` and dropped `Jeyaraman_2020`;
  `Muthu_2020` (spine surgery RCTs, 70 gold) replaces Jeyaraman.
- Ingestion reads SYNERGY+ source folders (`~/.synergy_dataset_source/synergy-dataset-plus/<key>/
  labels.csv + works_*.zip`) via `--source synergy-source`. The `synergy_dataset` CSV
  exporter keeps only open-access works with abstracts and dropped 50-96% of records
  *including gold* (Hall: 104 -> 4 gold). The CSVs in `synergy/raw/` are therefore NOT used.
- Abstracts: the source keeps abstracts only for OA works; `data backfill-abstracts`
  filled 30,774 from the OpenAlex API (cache `cache/openalex`, sha256 URL keys). 18,047
  still empty (absent in OpenAlex too); per-review empty rates 0.6%-49% in the audit.
- Episodes are scoped to each review's candidate pool (`Review.candidate_ids`).
  Citation expansion therefore only reaches in-pool papers (in-pool edge coverage
  47-87% of candidates, 93-100% of gold).
- Cutoff = review publication date (no search dates in SYNERGY); this only exposes
  extra non-gold papers between search and publication.
- Question = review title (SYNERGY `research_question` is inconsistent).
- Internal research artifact: do not redistribute works.jsonl (non-OA abstracts).

### Baselines: `runs/synergy-v3-baselines-r2` (array 1895103, 168/168 completed)

Config `configs/synergy_v3_baselines.json`. `report.md` + `summary.json` there. Mean
recall at B=10/20/40: bm25/keyword .21/.32/.44; snowball/hybrid .05/.08/.13;
snowball/keyword .05/.08/.12; snowball/citation .04/.04/.08; random/hybrid .02/.02/.04.
`runs/synergy-v3-baselines` (r1) is superseded (old snowball hybrid never searched).
Replay demo: `demo/meijboom_bm25_b40.html` (from r1 trace).

Caveat for analysis: inclusion requires exposure, not reading. BM25 includes 10
papers per 1-cost search (~377 exposed at B=40) while snowball pays 1 per read (~34),
so the matched paper-exposure analysis is required before headline claims.

## Session 2026-10-26/27 (commit d1b5295+): what now exists

Envs on scratch: `envs/ml` (vLLM 0.32, TRL, PEFT, matplotlib), `envs/emb` (SPECTER2/adapters).
`.venv` (pure Python) still runs CPU baselines. Tests: 42 pass locally (python3.12).

Data (all under `/scratch/users/kwx04/literature-search-agent/data`):
- `synergy-v3` frozen 8-review eval benchmark (unchanged).
- `synergy-v3-open-v2`: open-graph condition (grader feedback). Each review's universe
  += up to 5000 out-of-pool works its visible pool cites (most-cited first, gold-blind),
  fetched from OpenAlex with their references; 91,619 papers, audit ok, all gold visible.
  `synergy-v3-open.PARTIAL-*` is an invalid earlier attempt (OpenAlex budget hit).
- `synergy-ext-train-v2-base` (40 life-science reviews, split=train) and
  `synergy-ext-transfer-v2-base` (24 other-field reviews, split=transfer) are built; their
  abstract backfills are INCOMPLETE (OpenAlex budget). `*.PARTIAL-abstracts` dirs are not to
  be used. Review lists: `configs/reviews/ext_{train,transfer}.txt`.
  Missing request URLs: `cache/missing/ext-{train,transfer}-v2.txt` (transfer: first 620
  already fetched). Finish with `litsearch data fetch-urls` (from any IP with budget, then
  rsync the cache) or set OPENALEX_API_KEY, then rerun `farmshare/build_synergy_ext.sbatch`
  logic without the build step (backfill + audit) into the `-v2` names.

OpenAlex now enforces a daily per-IP budget without an API key (FarmShare's shared IP is
often exhausted; laptop IP has ~1000 list calls/day). The client fails loudly on budget
exhaustion, never writes partial artifacts without `--allow-partial`, and its cache keys
exclude credentials. `--list-missing` lists uncached URLs offline.

Runs (all `index_scope: pool`, i.e. per-review BM25 statistics; episodes now allow free
screening after the budget is spent -> r3):
- `runs/synergy-v3-baselines-r3` (168/168), analysis in `analysis/baselines-r3/analysis.md`.
  Recall B10/20/40: bm25 .24/.36/.52; snowball/hybrid .02/.07/.14; random .01/.02/.04.
- `runs/synergy-v3-open-baselines-r3` (168/168) same agents on the open graph.
- `runs/synergy-v3-api-r3` (216 cells) and `runs/synergy-v3-open-api-r3` (192 cells):
  OpenRouter sonnet-5.5 / haiku-5.5 / qwen3-32b (configs `configs/llm/v3_api.json`,
  `v3open_api.json`); launched as jobs 1899448/1899449.
- Smoke runs: `runs/api-smoke-v3` (valid). `api-smoke-v2.INVALID-ledger-bug` is invalid.

LLM agent (`src/litsearch/llm.py`): one model call per turn = free include/exclude of
unscreened papers + one charged action. Thinking policy: haiku reasoning disabled;
qwen3 via "/no_think" (system suffix; local vLLM uses enable_thinking=false); sonnet-5.5
reasoning is mandatory on OpenRouter (~130 tokens/turn) — state this in the write-up.

Spend: key in `~/.config/litsearch/openrouter.key` (600) on FarmShare; NEVER print it.
The user's $200 OpenRouter credit is for the whole quarter; project cap is $60 via the
shared ledger `spend/openrouter.jsonl` (file+thread locked; NFS flock is per-process).
Cross-check: `curl https://openrouter.ai/api/v1/key` usage minus 0.4926 (pre-project).

SPECTER2: `litsearch index` writes `index/specter2-<data>.{npy,ids.json}` (proximity
adapter for docs, adhoc_query adapter for queries; earlier runs that did not activate the
adapter were cancelled). Dense baselines: `configs/synergy_v3_dense_r3.json`,
`configs/synergy_v3_open_dense_r3.json`, run with
`LITSEARCH_BIN=$r/envs/emb/bin/litsearch` and `farmshare/eval_array.sbatch`.

## State as of 2026-10-31 (commit after 581eb1f)

Read `docs/RESULTS.md` first: it holds the current findings (Q1, grader question, Q3,
failure analysis, limitations). Full tables: `analysis/closed-r4/analysis.md`,
`analysis/open-r4/analysis.md` on scratch.

Completed runs (scratch `runs/`): baselines r3 (closed/open), snowball-tuned r3
(threshold 0.04 chosen on v3 train split, `snowball-tune-train`), API r4 (sonnet-5.5,
haiku-5.5, qwen3-32b; closed + open; r3 API dirs are superseded by r4 because of a parser
bug and a disallowed-tool->stop bug), `synergy-v3-qwen3-1.7b-r4` (small model prompted),
`ext-transfer-api-r4` (24 transfer reviews), `ext-train-teacher-haiku` (360 episodes).
Data `synergy-ext-train-v2` and `synergy-ext-transfer-v2` are now complete (OpenAlex key in
`~/.config/litsearch/openalex.key`, 10k requests/day). SPECTER2 indexes exist for v3 and
v3-open-v2. OpenRouter spend: ~$24.6 of the $60 project cap.

SFT data: `sft/teacher-haiku-v1.jsonl` (180 best-of-360 episodes, 2702 turns, 33 reviews).
Training smoke test passed on an L40S (job 1899823). GPU nodes need
`VLLM_USE_FLASHINFER_SAMPLER=0` (no nvcc).

In flight when this was written: dense baselines (arrays 1917278/1917280), transfer
baselines (1917325), SFT 1917322 -> GRPO 1917323 -> eval 1917365
(`farmshare/eval_small_models.sbatch`: base/SFT/GRPO on v3, transfer, open graph).

## State as of 2026-11-02

All planned experiments are done and written up in `docs/RESULTS.md` (Q1-Q4, grader
question, dense retrieval, test-split table, failure analysis, training pass, replays,
fresh-environment test). Analyses: `analysis/{closed,open,transfer}-r5` and
`analysis/small-{closed,open,transfer}-r5` (md copies in the repo; figures on scratch).
Checkpoints on scratch: `checkpoints/qwen3-1.7b-sft-v1`, `checkpoints/qwen3-1.7b-grpo-v1/final`
(per-step adapters + `grpo_log.jsonl`). Eval runs: `runs/synergy-v3-small-trained-r4`,
`runs/synergy-v3-open-small-r4`, `runs/ext-transfer-small-r4`. Dense runs:
`runs/synergy-v3-dense-r3`, `runs/synergy-v3-open-dense-r3`. Transfer baselines:
`runs/ext-transfer-baselines-r3`. Nodes barley-03/04 failed array tasks silently on
2026-10-31; jobs since then use `--exclude=barley-03,barley-04`.

## Next actions (optional; the completion standard is met)

1. Opus-5.5 hybrid B40 (~$7 of the remaining ~$35 cap).
2. An LLM agent with a SPECTER2 search tool (strongest retriever + agent screening).
3. GRPO with a larger FP penalty (lambda 0.3) to recover precision; second training seed.
4. Final report / slides from `docs/RESULTS.md`.

## Known design constraints and pitfalls

- The correct scratch path is `/scratch/users/$USER/...`, not `/scratch/$USER/...`.
- The official login is `login.farmshare.stanford.edu`; the working account name is
  `kwx04`, not `katherine`.
- Raw exports may be large. Avoid copying them back to the laptop or committing them.
- Current citation edges cover references among works present in the selected candidate
  pools. Measure and report graph coverage; bounded OpenAlex enrichment can follow.
- BM25 currently scores the allowed corpus in pure Python. Profile one real episode
  before launching all cells. If too slow, add a persisted or per-review cache rather
  than blindly increasing Slurm time.
- The review-year suffix is only a fallback cutoff. Prefer actual search dates from
  metadata when available, and document any conservative inference.
- Gold labels are private to the environment/evaluator. Never put them in prompts,
  seeds, observations, or retriever queries.
- Do not start QLoRA/GRPO merely to claim training. The explicit gate is at least 200
  valid trajectories plus a passing leakage audit and a one-GPU smoke test.
- Do not expose API keys in commands, logs, traces, commits, or handoff notes.

## Completion standard

Do not declare the one-week milestone complete until all of the following exist and are
verified:

- frozen real-data artifact plus manifest, splits, and passing audit;
- per-review/mode/budget baseline traces with hashes;
- aggregate summary and matched-budget comparison table/curves;
- at least one self-contained traversal replay;
- fresh-environment test results and reproducible run instructions;
- a candid limitations/failure analysis and an explicit pass/skip result for training.


"""Export one real evaluation review as a self-contained, offline-replayable example.

    python scripts/make_example.py [REVIEW_ID] [OUT_DIR]     # run where the data and LLM cache live

Writes OUT_DIR (default examples/eval_review):
  data/            the review's candidate pool in the normal store format (works, reviews, splits)
  config.json      the paper's closed-graph Haiku arms, B=40, with paths relative to OUT_DIR
  llm_cache.jsonl  every model reply those episodes used (request hash -> reply), so
                   scripts/run_example.py replays them without an API key
  expected.json    per-episode metrics of the original logged runs

The spend cap is 0, so nothing can be bought here: a reply missing from the cache is an error.
The script also checks that the replay equals the original logged runs. With no REVIEW_ID it
picks the evaluation review with the smallest candidate pool.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from litsearch.llm import OpenAIChatBackend  # noqa: E402
from litsearch.matrix import run_matrix  # noqa: E402
from litsearch.store import CorpusStore  # noqa: E402

SOURCES = ["configs/llm/v3_ablation.json", "configs/scale/rule_online_eval_haiku.json",
           "configs/scale/lenient_eval_haiku.json"]
METRICS = ("recall", "precision", "f1", "charged_cost", "included_count")


def main() -> None:
    configs = [json.loads((ROOT / p).read_text()) for p in SOURCES]
    store = CorpusStore.load(configs[0]["data_dir"])
    reviews = configs[2]["reviews"]
    sizes = {r: len(store.review(r).candidate_ids) for r in reviews}
    review_id = sys.argv[1] if len(sys.argv) > 1 else min(sizes, key=sizes.get)
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "examples" / "eval_review"
    review = store.review(review_id)
    print("candidate pools:", sizes, "->", review_id, "gold:", len(review.gold_ids))

    # An empty candidate list means the whole store is the pool.
    keep = (set(review.candidate_ids) | set(review.gold_ids)) if review.candidate_ids else set(store.papers)
    CorpusStore([p for i, p in store.papers.items() if i in keep], [review]).save(out / "data")
    (out / "data" / "splits.json").write_text(json.dumps({"test": [review_id]}) + "\n")

    agents, logged = [], {}
    for cfg in configs:
        for a in cfg["agents"]:
            if a["label"] == "haiku-5.5-prompt":  # T=0 duplicate of the prompt arm
                continue
            agents.append({**a, "_run_dir": cfg["output_dir"]})
    cache_dir = Path(agents[0]["cache_dir"])
    example = {"data_dir": "data", "reviews": [review_id], "index_scope": "pool", "seed": configs[0]["seed"],
               "budgets": [40], "output_dir": "runs", "agents": []}
    for a in agents:
        b = {k: v for k, v in a.items() if k not in ("_run_dir", "cache_dir", "spend_ledger", "spend_cap_usd")}
        example["agents"].append(b)
        for mode in a["modes"]:
            for r in range(int(a.get("repeats", 1))):
                name = f"{review_id}__{a['label']}__{mode}__b40__r{r}.json"
                logged[name] = {k: json.loads((Path(a["_run_dir"]) / name).read_text())["metrics"][k] for k in METRICS}
    (out / "config.json").write_text(json.dumps(example, indent=2) + "\n")
    (out / "expected.json").write_text(json.dumps(logged, indent=1, sort_keys=True) + "\n")

    used: set[str] = set()
    original = OpenAIChatBackend.cache_key

    def recording(self, payload):
        key = original(self, payload)
        used.add(key)
        return key

    OpenAIChatBackend.cache_key = recording
    with tempfile.TemporaryDirectory() as tmp:
        cfg = {**example, "data_dir": str(out / "data"), "output_dir": tmp,
               "agents": [{**a, "cache_dir": str(cache_dir), "spend_ledger": f"{tmp}/ledger.jsonl",
                           "spend_cap_usd": 0.0} for a in example["agents"]]}
        path = Path(tmp) / "config.json"
        path.write_text(json.dumps(cfg))
        bad = []
        for p in run_matrix(path):
            m = json.loads(p.read_text())["metrics"]
            if any(abs(m[k] - logged[p.name][k]) > 1e-9 for k in METRICS):
                bad.append((p.name, {k: m[k] for k in METRICS}, logged[p.name]))
    with (out / "llm_cache.jsonl").open("w", encoding="utf-8") as stream:
        for key in sorted(used):
            stream.write(json.dumps({"key": key, **json.loads((cache_dir / f"{key}.json").read_text())}) + "\n")
    print(f"{len(logged)} episodes, {len(used)} replies, mismatches with logged runs: {len(bad)}")
    for b in bad:
        print("MISMATCH", *b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

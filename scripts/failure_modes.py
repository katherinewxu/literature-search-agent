"""Where do missed gold studies go? (logged runs, no API spend; run where runs and data live)

    python scripts/failure_modes.py OUT_DIR     # writes OUT_DIR/failure_modes.md, failure_modes.json

Each gold study of each episode falls in one class:
  found          included by the agent
  rejected       shown to the agent (seed or tool result) but not included
  after STOP     not shown before the agent stopped, but shown to the same model's no-stop run with
                 the same seed, which repeats the agent's trajectory until its first STOP
  never shown    shown in neither run (other arms: not shown in the run)
Shares are per episode, averaged over repeats, then over reviews (macro), so "found" is recall.
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from anytime_stopping import SETTINGS, load  # noqa: E402

CLASSES = ("found", "rejected", "after STOP", "never shown")
CLOSED = {"Haiku 5.5": "Haiku closed {s} (T=0.7x3)",
          **{m: f"{m} closed {{s}} (T=0)" for m in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b")}}
WEB = {"transfer": "ext-transfer-web", "eval": "synergy-v3-web"}


@lru_cache
def gold_sets(data_dir):
    with open(Path(data_dir) / "reviews.jsonl", encoding="utf-8") as stream:
        return {r["id"]: frozenset(r["gold_ids"]) for r in map(json.loads, stream)}


def shown(run):
    ids = set(run["seed_ids"])
    for e in run["trace"]:
        ids.update(e["result_ids"])
    return ids


def classify(run, later=None):
    gold = gold_sets(run["matrix"]["data_dir"])[run["episode"]["review_id"]]
    found = gold & set(run["predictions"])
    seen = (gold & shown(run)) - found
    rest = gold - found - seen
    after = rest & shown(later) if later is not None else frozenset()
    assert abs(len(found) / len(gold) - run["metrics"]["recall"]) < 1e-9, run["episode"]["review_id"]
    return [len(x) / len(gold) for x in (found, seen, after, rest - after)]


def shares(runs, later=None):
    per_review = {}
    for rv, rs in runs.items():
        by_rep = {r["matrix"]["repeat"]: r for r in (later or {}).get(rv, [])}
        rows = [classify(r, by_rep.get(r["matrix"]["repeat"])) for r in rs]
        per_review[rv] = [statistics.fmean(c) for c in zip(*rows)]
    return per_review


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    settings = defaultdict(dict)
    for model, key in CLOSED.items():
        for s in ("transfer", "eval"):
            for arm, spec in SETTINGS[key.format(s=s)].items():
                settings[f"closed, 32 held-out, {model}"].setdefault(arm, {}).update(load(*spec))
    for s, d in WEB.items():
        settings[f"live web, {s}, Haiku 5.5"] = {
            "agent": load(f"{d}-r5", "haiku-5.5", "hybrid"), "no-stop": load(f"{d}-nostop", "haiku-5.5-nostop", "hybrid"),
            "prompt-only": load(f"{d}-prompt", "haiku-5.5-prompt", "hybrid"),
            "no-loop": load(f"{d}-static", "haiku-5.5-static", "keyword")}
    md = ["# Where missed gold studies go (B=40, macro over reviews)", "", __doc__.split("\n\n", 2)[2].strip(), "",
          "| setting | arm | reviews | " + " | ".join(CLASSES) + " |", "|---|---|---|" + "---|" * len(CLASSES)]
    res = {}
    for name, arms in settings.items():
        for arm, runs in arms.items():
            if not runs:
                continue
            per = shares(runs, arms.get("no-stop") if arm == "agent" else None)
            mean = [statistics.fmean(v[i] for v in per.values()) for i in range(len(CLASSES))]
            res.setdefault(name, {})[arm] = {"reviews": len(per), **dict(zip(CLASSES, mean))}
            cells = [f"{x:.3f}" if c != "after STOP" or arm == "agent" else "" for c, x in zip(CLASSES, mean)]
            md.append(f"| {name} | {arm} | {len(per)} | " + " | ".join(cells) + " |")
    (out / "failure_modes.md").write_text("\n".join(md) + "\n")
    (out / "failure_modes.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

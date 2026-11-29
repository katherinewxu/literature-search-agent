"""Two robustness checks for the stopping results (held-out transfer 24 + eval 8 reviews, B=40).

    python scripts/workshop_checks.py OUT_DIR      # writes OUT_DIR/workshop_checks.md, workshop_checks.json

1. Online enforcement. The floor+patience rule (f=.5, k=3) enforced by the environment while the
   prompt-only agent runs (src/litsearch/stoprule.py; runs/scale-{split}-rule), against the offline
   truncation of the logged prompt-only run with the same seed. Reports exact agreement and the paired
   comparison with the agent's own stop.
2. Second wording. A differently worded budget instruction without search-strategy hints
   (runs/scale-{split}-prompt2, T=0), against the original wording, the plain agent and no-loop.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anytime_stopping import compare, fmt_cmp, load, per_review  # noqa: E402

from litsearch.stoprule import rule_point  # noqa: E402

F, K = 0.5, 3
# model -> split -> (dir of logged arms, label prefix, temperature tag)
LOGGED = {"Haiku 5.5": {"transfer": ("ext-transfer-ablation", "haiku-5.5", "-t07"),
                        "eval": ("synergy-v3-ablation", "haiku-5.5", "-t07")}}
for tag in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b"):
    LOGGED[tag] = {s: (f"scale-{s}-models", tag, "") for s in ("transfer", "eval")}


def metrics(r):
    return r["metrics"]["recall"], r["metrics"]["f1"], r["metrics"]["charged_cost"]


def mean(d, i):
    return statistics.fmean(v[i] for v in d.values()) if d else float("nan")


def arm(model, suffix, mode="hybrid", t=None):
    out = {}
    for split, (d, p, tt) in LOGGED[model].items():
        out.update(load(d, f"{p}{suffix}{tt if t is None else t}", mode))
    return out


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    md = ["# Robustness checks for the stopping results (held-out 32 reviews, B=40)", "",
          f"## 1. Floor+patience rule (f={F}, k={K}) enforced online vs offline truncation", "",
          "| model | episodes | exact match (spend and recall) | online recall | offline recall | online spend | "
          "offline spend | online − agent's own stop (recall) | online − own stop (F1) |",
          "|---|---|---|---|---|---|---|---|---|"]
    res = {"online": {}, "prompt2": {}}
    for model, splits in LOGGED.items():
        online, full = {}, arm(model, "-prompt")
        for split, (_, p, tt) in splits.items():
            online.update(load(f"scale-{split}-rule", f"{p}-prompt-rule{tt}", "hybrid"))
        pairs = []
        for rv, runs in online.items():
            by_rep = {r["matrix"]["repeat"]: r for r in full.get(rv, [])}
            for r in runs:
                o = by_rep.get(r["matrix"]["repeat"])
                if o is not None:
                    pairs.append((metrics(r), rule_point(o, F, K)))
        if not pairs:
            continue
        match = sum(abs(a[0] - b[0]) < 1e-9 and a[2] == b[2] for a, b in pairs) / len(pairs)
        own = per_review(arm(model, ""), metrics)
        on = per_review(online, metrics)
        md.append(f"| {model} | {len(pairs)} | {match:.0%} | {statistics.fmean(a[0] for a, _ in pairs):.3f} | "
                  f"{statistics.fmean(b[0] for _, b in pairs):.3f} | {statistics.fmean(a[2] for a, _ in pairs):.1f} | "
                  f"{statistics.fmean(b[2] for _, b in pairs):.1f} | {fmt_cmp(compare(own, on, 0))} | "
                  f"{fmt_cmp(compare(own, on, 1))} |")
        res["online"][model] = {"episodes": len(pairs), "exact_match": match}

    md += ["", "## 2. Second wording of the budget instruction (T=0, one run per review)", "",
           "Wording 2: \"NOTE ON BUDGET: unused budget is wasted, and there is no credit for finishing early. Keep "
           "choosing search or citation actions until your remaining budget is 0; choose stop only once no budget "
           "is left.\" (no search-strategy hints). Haiku's original-wording comparator is its T=0 prompt-only run; "
           "its agent and no-loop comparators are T=0.7 means over three runs.", "",
           "| model | reviews | wording 2 recall | F1 | spend | − agent (recall) | − agent (F1) | − wording 1 (recall) | "
           "− wording 1 (F1) | − no-loop (recall) | − no-loop (F1) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for model, splits in LOGGED.items():
        p2 = {}
        for split, (_, p, _tt) in splits.items():
            p2.update(load(f"scale-{split}-prompt2", f"{p}-prompt2", "hybrid"))
        if not p2:
            continue
        p2 = per_review(p2, metrics)
        t1 = "" if model == "Haiku 5.5" else None
        agent, w1 = per_review(arm(model, ""), metrics), per_review(arm(model, "-prompt", t=t1), metrics)
        noloop = per_review(arm(model, "-static", mode="keyword"), metrics)
        cells = [fmt_cmp(compare(base, p2, i)) for base in (agent, w1, noloop) for i in (0, 1)]
        md.append(f"| {model} | {len(p2)} | {mean(p2, 0):.3f} | {mean(p2, 1):.3f} | {mean(p2, 2):.1f} | " + " | ".join(cells) + " |")
        res["prompt2"][model] = {"reviews": len(p2), "recall": mean(p2, 0), "f1": mean(p2, 1), "spend": mean(p2, 2),
                                 "agent_recall": mean(agent, 0), "w1_recall": mean(w1, 0), "noloop_recall": mean(noloop, 0)}
    (out / "workshop_checks.md").write_text("\n".join(md) + "\n")
    (out / "workshop_checks.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

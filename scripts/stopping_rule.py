"""A cross-model stopping rule, tuned on the 40 training reviews, tested on the 32 held-out reviews.

    python scripts/stopping_rule.py OUT_DIR        # writes OUT_DIR/stopping_rule.md, stopping_rule.json

Rule family (observable signals only, never gold): floor-f + patience-k fires at the first paid step
where the agent has spent at least f*B AND the last k paid steps added no inclusion. f=0 is the plain
patience rule; k=inf never fires (full budget). The rule is applied offline to the full-budget
traces of the prompt-only arm (the recommended agent), so its recall/spend is exactly what an
environment that enforces the rule would have produced on those trajectories.

Selection (train40 only): the cheapest rule (lowest mean spend, averaged over the four models)
whose recall, averaged over models, keeps at least RETAIN of each model's full-budget recall,
with the per-model worst case reported. The chosen rule is then frozen and evaluated on transfer
(24) + eval (8), paired over reviews against (a) the full budget and (b) the agent's own stop.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from anytime_stopping import SETTINGS, compare, f1, fmt_cmp, load, per_review  # noqa: E402

RETAIN = 0.97
FLOORS = [0.0, 0.25, 0.5, 0.6, 0.75]
PATIENCE = [2, 3, 4, 5, 6, 8, 10]
MODELS = {"Haiku 5.5": ("Haiku closed {s} (T=0.7x3)"), **{m: f"{m} closed {{s}} (T=0)"
          for m in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b")}}
TRAIN, TEST = ["train40"], ["transfer", "eval"]


def rule_point(run, floor, k):
    """(recall, f1, spend) where floor-f + patience-k first fires, else the run's final metrics."""
    budget = run["episode"]["budget"]
    segs, cur = [], None
    for s in run["trace"]:
        if s["charged_cost"] > 0 or cur is None:
            if cur is not None:
                segs.append(cur)
            cur = {"start_inc": segs[-1]["end_inc"] if segs else 0, "end": s}
        else:
            cur["end"] = s
        cur["end_inc"] = len(s["included_ids"])
    if cur is not None:
        segs.append(cur)
    dry = 0
    for g in segs:
        dry = dry + 1 if g["end_inc"] <= g["start_inc"] else 0
        e = g["end"]
        spent = budget - e["budget_after"]
        if dry >= k and spent >= floor * budget:
            return e["recall_after"], f1(e["precision_after"], e["recall_after"]), spent
    m = run["metrics"]
    return m["recall"], m["f1"], m["charged_cost"]


def metrics(r):
    return r["metrics"]["recall"], r["metrics"]["f1"], r["metrics"]["charged_cost"]


def gather(model, splits, arm):
    out = {}
    for s in splits:
        spec = SETTINGS[MODELS[model].format(s=s)][arm]
        out.update(load(*spec))
    return out


def mean(d, i):
    return statistics.fmean(v[i] for v in d.values())


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    out.mkdir(parents=True, exist_ok=True)
    train = {m: gather(m, TRAIN, "prompt-only") for m in MODELS}
    grid = []
    for f in FLOORS:
        for k in PATIENCE:
            ratios, spends, per = [], [], {}
            for m, runs in train.items():
                full = per_review(runs, metrics)
                rule = per_review(runs, lambda r, f=f, k=k: rule_point(r, f, k))
                ratios.append(mean(rule, 0) / mean(full, 0))
                spends.append(mean(rule, 2))
                per[m] = (ratios[-1], spends[-1])
            grid.append({"floor": f, "k": k, "retain": statistics.fmean(ratios), "worst": min(ratios),
                         "spend": statistics.fmean(spends), "per_model": per})
    ok = [g for g in grid if g["retain"] >= RETAIN]
    best = min(ok, key=lambda g: (g["spend"], -g["retain"]))
    plain = min((g for g in ok if g["floor"] == 0.0), key=lambda g: (g["spend"], -g["retain"]), default=None)

    md = ["# A cross-model stopping rule (tuned on train40, tested on transfer + eval)", "",
          f"Rule: stop at the first paid step with spend >= f*B and k consecutive dry paid steps. Applied offline to "
          f"the prompt-only arm's full-budget traces. Selection on train40: cheapest rule keeping >= {RETAIN:.0%} of "
          "full-budget recall on average over the four models.", "",
          "## Train40 grid (mean over models)", "", "| floor f | patience k | recall kept | worst model | mean spend |",
          "|---|---|---|---|---|"]
    for g in sorted(grid, key=lambda g: (g["floor"], g["k"])):
        mark = " **(chosen)**" if g is best else (" (best f=0)" if g is plain else "")
        md.append(f"| {g['floor']:.2f} | {g['k']}{mark} | {g['retain']:.3f} | {g['worst']:.3f} | {g['spend']:.1f} |")
    md += ["", f"Chosen: f={best['floor']}, k={best['k']}. Best plain patience (f=0): "
           f"{'k=' + str(plain['k']) if plain else 'none qualifies'}.", ""]

    res = {"chosen": {"floor": best["floor"], "k": best["k"]}, "plain": plain and {"k": plain["k"]}, "test": {}}
    md += ["## Held-out test (transfer 24 + eval 8 = 32 reviews)", "",
           "| model | rule | reviews | recall | F1 | spend | recall vs full budget | spend vs full | recall vs agent's own stop | F1 vs agent |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for m in MODELS:
        full_runs, own_runs = gather(m, TEST, "prompt-only"), gather(m, TEST, "agent")
        full, own = per_review(full_runs, metrics), per_review(own_runs, metrics)
        rules = [("agent's own stop", own), ("prompt-only, full budget", full)]
        rules.append((f"prompt-only + f={best['floor']}, k={best['k']}",
                      per_review(full_runs, lambda r: rule_point(r, best["floor"], best["k"]))))
        if plain and plain is not best:
            rules.append((f"prompt-only + patience-{plain['k']}",
                          per_review(full_runs, lambda r: rule_point(r, 0.0, plain["k"]))))
        res["test"][m] = {}
        for name, pr in rules:
            common = {rv: pr[rv] for rv in pr if rv in full and rv in own}
            vs_full = "—" if pr is full else fmt_cmp(compare(full, common, 0))
            sp_full = "—" if pr is full else f"{mean(common, 2) - mean({rv: full[rv] for rv in common}, 2):+.1f}"
            vs_own = "—" if pr is own else fmt_cmp(compare(own, common, 0))
            f_own = "—" if pr is own else fmt_cmp(compare(own, common, 1))
            md.append(f"| {m} | {name} | {len(common)} | {mean(common, 0):.3f} | {mean(common, 1):.3f} | "
                      f"{mean(common, 2):.1f} | {vs_full} | {sp_full} | {vs_own} | {f_own} |")
            res["test"][m][name] = [mean(common, i) for i in range(3)]
    (out / "stopping_rule.md").write_text("\n".join(md) + "\n")
    (out / "stopping_rule.json").write_text(json.dumps({"grid": grid, **res}, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

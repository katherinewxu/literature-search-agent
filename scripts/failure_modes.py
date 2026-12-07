"""Where do missed gold studies go? (logged runs, no API spend; run where runs and data live)

    python scripts/failure_modes.py OUT_DIR     # writes OUT_DIR/failure_modes.md, failure_modes.json

1. Gold studies at the end of each arm: found (included), rejected (shown as a seed or tool result but
   not included), never shown. "found" is recall.
2. The same split inside the no-stop run at the agent's first STOP request, with the rest divided into
   studies shown only after that STOP and studies never shown. Runs that never asked to stop early are
   split at their end. One trajectory, so nothing depends on two runs matching.
3. Coverage: share of gold shown by the agent and by the no-loop list cut at the agent's own spend, and
   by the no-stop agent and the list at full budget.
4. Share of episodes in which the agent's paid actions are a prefix of the no-stop run's.
Everything is averaged over repeats, then over reviews (macro).
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from anytime_stopping import SETTINGS, compare, first_refused_stop, fmt_cmp, load  # noqa: E402

CLOSED = {"Haiku 5.5": "Haiku closed {s} (T=0.7x3)",
          **{m: f"{m} closed {{s}} (T=0)" for m in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b")}}
WEB = {"transfer": "ext-transfer-web", "eval": "synergy-v3-web"}


@lru_cache
def gold_sets(data_dir):
    with open(Path(data_dir) / "reviews.jsonl", encoding="utf-8") as stream:
        return {r["id"]: frozenset(r["gold_ids"]) for r in map(json.loads, stream)}


def gold_of(run):
    return gold_sets(run["matrix"]["data_dir"])[run["episode"]["review_id"]]


def shown(run, spend=None):
    """Papers shown by the time ``spend`` calls were spent (default: whole run)."""
    ids, b = set(run["seed_ids"]), run["episode"]["budget"]
    for e in run["trace"]:
        if spend is not None and b - e["budget_after"] > spend:
            break
        ids.update(e["result_ids"])
    return ids


def included(run, spend=None):
    inc, b = set(), run["episode"]["budget"]
    for e in run["trace"]:
        if spend is not None and b - e["budget_after"] > spend:
            break
        inc = set(e["included_ids"])
    return inc


def final_split(run):
    gold = gold_of(run)
    found, seen = gold & included(run), gold & shown(run)
    assert abs(len(found) / len(gold) - run["metrics"]["recall"]) < 1e-9
    return len(found) / len(gold), len(seen - found) / len(gold), len(gold - seen) / len(gold)


def stop_split(run):
    gold, stop = gold_of(run), first_refused_stop(run)
    s = stop[2] if stop else None
    found, seen, later = gold & included(run, s), gold & shown(run, s), gold & shown(run)
    n = len(gold)
    return len(found) / n, len(seen - found) / n, len(later - seen) / n, len(gold - later) / n


def coverage(run, spend=None):
    gold = gold_of(run)
    return len(gold & shown(run, spend)) / len(gold)


def paid(run):
    return [json.dumps(e["action"], sort_keys=True) for e in run["trace"] if e["charged_cost"] > 0]


def per(runs, fn):
    return {rv: tuple(statistics.fmean(c) for c in zip(*map(fn, rs))) for rv, rs in runs.items()}


def mean(d, i=0):
    return statistics.fmean(v[i] for v in d.values())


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
    ds = "deepseek-v4.1-flash"
    for arm, suffix, mode in (("agent", "", "hybrid"), ("no-stop", "-nostop", "hybrid"),
                              ("prompt-only", "-prompt", "hybrid"), ("no-loop", "-static", "keyword")):
        for s in ("transfer", "eval"):
            settings[f"live web, 32 held-out, {ds}"].setdefault(arm, {}).update(
                load(f"scale-web-{s}-models", f"{ds}{suffix}", mode))
    one = ["| setting | arm | reviews | found | rejected | never shown |", "|---|---|---|---|---|---|"]
    two = ["| setting | found | rejected | shown only after STOP | never shown |", "|---|---|---|---|---|"]
    three = ["| setting | agent | list at agent's spend | list − agent | no-stop | list, full budget | list − no-stop |",
             "|---|---|---|---|---|---|---|"]
    four = ["| setting | episodes | agent's paid actions are a prefix of the no-stop run's |", "|---|---|---|"]
    res = {}
    for name, arms in settings.items():
        res[name] = {}
        for arm, runs in arms.items():
            p = per(runs, final_split)
            v = [mean(p, i) for i in range(3)]
            res[name][arm] = v
            one.append(f"| {name} | {arm} | {len(p)} | " + " | ".join(f"{x:.3f}" for x in v) + " |")
        agent, ns, nl = arms["agent"], arms["no-stop"], arms["no-loop"]
        p = per(ns, stop_split)
        res[name]["at first STOP"] = [mean(p, i) for i in range(4)]
        two.append(f"| {name} | " + " | ".join(f"{x:.3f}" for x in res[name]["at first STOP"]) + " |")
        cov_a, cov_n = per(agent, lambda r: (coverage(r),)), per(ns, lambda r: (coverage(r),))
        cov_l = per(nl, lambda r: (coverage(r),))
        cut = {rv: (statistics.fmean(coverage(x, r["metrics"]["charged_cost"]) for r in rs for x in nl[rv]),)
               for rv, rs in agent.items() if rv in nl}
        res[name]["coverage"] = {"agent": mean(cov_a), "list_cut": mean(cut), "nostop": mean(cov_n), "list": mean(cov_l),
                                 "list_cut-agent": compare(cov_a, cut, 0), "list-nostop": compare(cov_n, cov_l, 0)}
        three.append(f"| {name} | {mean(cov_a):.3f} | {mean(cut):.3f} | {fmt_cmp(compare(cov_a, cut, 0))} | "
                     f"{mean(cov_n):.3f} | {mean(cov_l):.3f} | {fmt_cmp(compare(cov_n, cov_l, 0))} |")
        hit = total = 0
        for rv, rs in agent.items():
            by_rep = {r["matrix"]["repeat"]: r for r in ns.get(rv, [])}
            for r in rs:
                o = by_rep.get(r["matrix"]["repeat"])
                if o is not None:
                    total, a = total + 1, paid(r)
                    hit += paid(o)[: len(a)] == a
        res[name]["prefix"] = [hit, total]
        four.append(f"| {name} | {total} | {hit / total:.0%} |")
    md = ["# Where missed gold studies go (B=40, macro over reviews)", "", "## 1. End of each arm", "", *one, "",
          "## 2. At the first STOP request, within the no-stop run", "", *two, "",
          "## 3. Gold studies shown, equal spend", "", *three, "", "## 4. Trajectory agreement", "", *four]
    (out / "failure_modes.md").write_text("\n".join(md) + "\n")
    (out / "failure_modes.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

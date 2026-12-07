"""Final runs (Dec 6): Sonnet 5.5 on the 32 held-out reviews, T=0.7 repeats, CLEF with lenient inclusion.

    python scripts/final_runs.py OUT_DIR     # writes OUT_DIR/final_runs.md (no API spend)

1. Sonnet 5.5, closed graph, B=40, T=0, five arms: paired comparisons over reviews (transfer 24, eval 8,
   pooled 32), gain from continuing past the first STOP inside the no-stop run, equal-spend and equal-inclusion
   comparison with the no-loop list, coverage split, and the frozen stopping rule.
2. DeepSeek, GPT-6 Luna, Qwen3-32B, T=0.7, two runs per review: the same comparisons on two-run means, and
   the SD between the two runs' 32-review mean recall, next to the T=0 runs.
3. CLEF TAR 2017, prompt + "when in doubt, include" against the prompt, agent and no-loop arms, and the frozen rule.
4. Sonnet 5.5 on CLEF TAR 2017 and on the 40 training reviews. The training run hit the spend cap, so only reviews
   with all five arms are used (the cap cut by queue order, not by outcome). Pooled with the held-out reviews, and
   the API cost per episode.
These analyses were added after the 61-test Holm family and are descriptive.
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import free_checks as fc  # noqa: E402
from anytime_stopping import compare, first_refused_stop, fmt_cmp, load, per_review  # noqa: E402
from failure_modes import coverage, final_split, included, gold_of  # noqa: E402

from litsearch.stoprule import rule_point  # noqa: E402

ARMS = {"agent": ("", "hybrid"), "no-stop": ("-nostop", "hybrid"), "prompt-only": ("-prompt", "hybrid"),
        "lenient": ("-prompt-lenient", "hybrid"), "no-loop": ("-static", "keyword")}
COMPS = [("no-stop", "agent"), ("prompt-only", "agent"), ("no-loop", "agent"), ("prompt-only", "no-loop"),
         ("lenient", "prompt-only"), ("lenient", "no-loop")]


def m(r):
    x = r["metrics"]
    return x["recall"], x["f1"], x["charged_cost"], x["precision"], x["included_count"]


def mean(d, i=0):
    return statistics.fmean(v[i] for v in d.values())


def table(arms):
    rows = ["| arm | reviews | recall | precision | F1 | included | spend |", "|---|---|---|---|---|---|---|"]
    for a, d in arms.items():
        rows.append(f"| {a} | {len(d)} | {mean(d, 0):.3f} | {mean(d, 3):.3f} | {mean(d, 1):.3f} | {mean(d, 4):.1f} | {mean(d, 2):.1f} |")
    rows += ["", "| comparison | recall | F1 |", "|---|---|---|"]
    for b, a in COMPS:
        if a in arms and b in arms:
            rows.append(f"| {b} − {a} | {fmt_cmp(compare(arms[a], arms[b], 0))} | {fmt_cmp(compare(arms[a], arms[b], 1))} |")
    return rows + [""]


def stop_gain(runs):
    """Reviews with no early STOP count as zero gain."""
    at, fin, asked, n = {}, {}, 0, 0
    for rv, rs in runs.items():
        pts = []
        for r in rs:
            p, n = first_refused_stop(r), n + 1
            asked += p is not None
            f = (r["metrics"]["recall"], r["metrics"]["f1"])
            pts.append(((p or f)[:2], f))
        at[rv] = tuple(statistics.fmean(x[0][i] for x in pts) for i in range(2))
        fin[rv] = tuple(statistics.fmean(x[1][i] for x in pts) for i in range(2))
    return f"asked to stop early in {asked}/{n} runs; recall after continuing − at first STOP {fmt_cmp(compare(at, fin, 0))}"


def equal_inclusion(agent, nl):
    """No-loop inclusions, in the order made, cut to the agent's count on the same review."""
    a, b = {}, {}
    for rv, rs in agent.items():
        xs, ys = [], []
        for r in rs:
            for x in nl[rv]:
                gold, order = gold_of(x), []
                final = included(x)
                for e in x["trace"]:
                    order += [i for i in e["included_ids"] if i in final and i not in order]
                k = len(included(r))
                xs.append(r["metrics"]["recall"])
                ys.append(len(gold & set(order[:k])) / len(gold))
        a[rv], b[rv] = (statistics.fmean(xs),), (statistics.fmean(ys),)
    return a, b


def extras(raw):
    ag, ns, nl = raw["agent"], raw["no-stop"], raw["no-loop"]
    own, full = per_review(ag, m), per_review(raw["prompt-only"], m)
    rule = per_review(raw["prompt-only"], lambda r: rule_point(r, 0.5, 3))
    a, n = fc.equal_spend(ag, nl)
    ia, il = equal_inclusion(ag, nl)
    pa, pn = fc.equal_spend(raw["prompt-only"], nl)
    cov = {rv: (statistics.fmean(coverage(r) for r in rs),) for rv, rs in ag.items()}
    cut = {rv: (statistics.fmean(coverage(x, r["metrics"]["charged_cost"]) for r in rs for x in nl[rv]),)
           for rv, rs in ag.items()}
    md = [f"- No-stop run: {stop_gain(ns)}.",
          f"- Equal spend, agent − list: recall {fmt_cmp(compare(n, a, 0))}; F1 {fmt_cmp(compare(n, a, 1))}.",
          f"- Equal spend, prompt-only − list: recall {fmt_cmp(compare(pn, pa, 0))}; F1 {fmt_cmp(compare(pn, pa, 1))}.",
          f"- Equal inclusion count, agent − list: recall {fmt_cmp(compare(il, ia, 0))}.",
          f"- Gold shown at equal spend: agent {mean(cov):.3f}, list {mean(cut):.3f}; list − agent {fmt_cmp(compare(cov, cut, 0))}.",
          f"- Frozen rule on prompt-only: keeps {mean(rule) / mean(full):.1%} of full-budget recall, spend {mean(rule, 2):.1f} vs "
          f"{mean(full, 2):.1f}; rule − agent's own stop {fmt_cmp(compare(own, rule, 0))}.", "",
          "| arm | found | rejected | never shown |", "|---|---|---|---|"]
    for arm, runs in raw.items():
        s = per_review(runs, final_split)
        md.append(f"| {arm} | " + " | ".join(f"{mean(s, i):.3f}" for i in range(3)) + " |")
    return md + [""]


def gather(dirs, tag, t="", arms=ARMS):
    raw = {}
    for a, (suf, mode) in arms.items():
        d = {}
        for x in dirs:
            d.update(load(x, f"{tag}{suf}{t}", mode))
        if d:
            raw[a] = d
    return raw


def complete(raw):
    """Keep only reviews present in every arm."""
    keep = set.intersection(*(set(v) for v in raw.values()))
    return {a: {rv: rs for rv, rs in v.items() if rv in keep} for a, v in raw.items()}


def cost_rows(dirs, tag):
    rows, stats = ["| arm | episodes | API cost per episode (USD) |", "|---|---|---|"], defaultdict(int)
    for a, (suf, mode) in ARMS.items():
        c = [fc.run_cost(r, d, tag + suf, stats) for d in dirs for rs in load(d, tag + suf, mode).values() for r in rs]
        rows.append(f"| {a} | {len(c)} | {statistics.fmean(c):.3f} |")
    return rows + ["", f"Turns priced from the cached usage record: {stats['hit']}; estimated from length: {stats['miss']}.", ""]


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    md = ["# Final runs: Sonnet 5.5 held-out, T=0.7 repeats, CLEF lenient (B=40)", ""]
    S = {"transfer, 24 reviews": ["scale-transfer-sonnet"], "eval, 8 reviews": ["scale-eval-sonnet"],
         "pooled, 32 held-out reviews": ["scale-transfer-sonnet", "scale-eval-sonnet"]}
    for name, dirs in S.items():
        raw = gather(dirs, "sonnet-5.5")
        md += [f"## Sonnet 5.5, closed graph, T=0, {name}", "", *table({a: per_review(v, m) for a, v in raw.items()}), *extras(raw)]
    three = {k: v for k, v in ARMS.items() if k != "lenient"}
    for tag in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b"):
        raw = gather(["scale-transfer-t07", "scale-eval-t07"], tag, "-t07", three)
        t0 = gather(["scale-transfer-models", "scale-eval-models"], tag, "", three)
        md += [f"## {tag}, closed graph, T=0.7, two runs, 32 held-out reviews", "", *table({a: per_review(v, m) for a, v in raw.items()})]
        md += ["| arm | T=0 recall | T=0.7 run 1 | run 2 | SD of the mean between runs | mean per-review abs. difference |", "|---|---|---|---|---|---|"]
        for a, runs in raw.items():
            by = defaultdict(list)
            for rs in runs.values():
                assert len(rs) == 2
                for r in rs:
                    by[r["matrix"]["repeat"]].append(r["metrics"]["recall"])
            ms = [statistics.fmean(v) for _, v in sorted(by.items())]
            gap = statistics.fmean(abs(rs[0]["metrics"]["recall"] - rs[1]["metrics"]["recall"]) for rs in runs.values())
            md.append(f"| {a} | {mean(per_review(t0[a], m)):.3f} | {ms[0]:.3f} | {ms[1]:.3f} | {statistics.stdev(ms):.3f} | {gap:.3f} |")
        md += ["", *extras(raw)]
    for tag in ("haiku-5.5", "deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b"):
        raw = gather(["clef-models", "clef-lenient"], tag)
        arms = {a: per_review(v, m) for a, v in raw.items()}
        rule = per_review(raw["lenient"], lambda r: rule_point(r, 0.5, 3))
        md += [f"## CLEF TAR 2017, {tag}, T=0, 26 topics", "", *table(arms),
               f"Frozen rule on lenient: keeps {mean(rule) / mean(arms['lenient']):.1%} of full-budget recall, spend {mean(rule, 2):.1f} vs "
               f"{mean(arms['lenient'], 2):.1f}.", ""]
    raw = gather(["clef-sonnet"], "sonnet-5.5")
    md += ["## CLEF TAR 2017, Sonnet 5.5, T=0, 26 topics", "", *table({a: per_review(v, m) for a, v in raw.items()}), *extras(raw)]
    tr = gather(["scale-train40-sonnet"], "sonnet-5.5")
    n_any, tr = len(set().union(*tr.values())), complete(tr)
    n = len(tr["agent"])
    md += [f"## Sonnet 5.5, closed graph, T=0, training split, {n} reviews with all five arms ({n_any} started, 40 planned)", "",
           *table({a: per_review(v, m) for a, v in tr.items()}), *extras(tr)]
    held = gather(S["pooled, 32 held-out reviews"], "sonnet-5.5")
    pool = {a: {**held[a], **tr[a]} for a in ARMS}
    assert all(len(v) == n + 32 for v in pool.values())
    md += [f"## Sonnet 5.5, closed graph, T=0, held-out + training, {n + 32} reviews", "",
           *table({a: per_review(v, m) for a, v in pool.items()}), *extras(pool)]
    for name, dirs in (("closed graph", ["scale-transfer-sonnet", "scale-eval-sonnet", "scale-train40-sonnet"]), ("CLEF", ["clef-sonnet"])):
        md += [f"## Sonnet 5.5 API cost per episode, {name}", "", *cost_rows(dirs, "sonnet-5.5")]
    (out / "final_runs.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

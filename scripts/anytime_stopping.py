"""Anytime recall curves and offline stopping rules, computed from logged traces (no API spend).

    python scripts/anytime_stopping.py OUT_DIR

For every setting below that has runs on disk:
  * anytime curve: mean recall as a function of budget spent (0..B) per arm. An episode that
    stopped early keeps its final recall for the rest of the budget.
  * offline stopping rules applied to the full-budget traces (no-stop and prompt-only arms).
    Rules use only what the agent can see (paid actions and its own inclusions), never gold:
      patience-k: stop after k consecutive paid actions that led to no new inclusion.
    Each rule gives (recall, F1, spend) per episode; compared paired over reviews with the agent's
    own stopping (bootstrap CI + exact sign test), averaging repeats within a review first.
  The agent's own stop comes from the agent arm (an independent trajectory): refused STOPs are
    not marked in no-stop traces.
Writes OUT_DIR/anytime_stopping.md, anytime.json (curves), and figA1_anytime.png.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from web_robust import RUNS, boot_ci, sign_test  # noqa: E402

B = 40
# setting -> arm -> (run dir, label, mode). Missing dirs are skipped.
SETTINGS: dict[str, dict[str, tuple[str, str, str]]] = {}


def _arms(d, p, t):
    return {"agent": (d, f"{p}{t}", "hybrid"), "no-stop": (d, f"{p}-nostop{t}", "hybrid"),
            "prompt-only": (d, f"{p}-prompt{t}", "hybrid"), "no-loop": (d, f"{p}-static{t}", "keyword")}


SETTINGS["Haiku closed transfer (T=0.7x3)"] = _arms("ext-transfer-ablation", "haiku-5.5", "-t07")
SETTINGS["Haiku closed eval (T=0.7x3)"] = _arms("synergy-v3-ablation", "haiku-5.5", "-t07")
SETTINGS["Haiku closed train40 (T=0.7x3)"] = _arms("scale-train40-haiku", "haiku-5.5", "-t07")
for split in ("transfer", "eval", "train40"):
    for tag in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b"):
        SETTINGS[f"{tag} closed {split} (T=0)"] = _arms(f"scale-{split}-models", tag, "")
RULES = [2, 3, 4, 6, 8]


def load(d, label, mode):
    out = defaultdict(list)  # review -> [run]
    for p in sorted((RUNS / d).glob(f"*__{label}__{mode}__b{B}__r*.json")):
        r = json.loads(p.read_text())
        out[r["episode"]["review_id"]].append(r)
    return out


def spent_curve(run):
    """Recall after each unit of spend: list of length B+1 (index = budget spent)."""
    curve, rec, budget = [0.0] * (B + 1), 0.0, run["episode"]["budget"]
    last = 0
    for s in run["trace"]:
        spent = budget - s["budget_after"]
        for c in range(last, min(spent, B + 1)):
            curve[c] = rec
        last = max(last, min(spent, B + 1))
        rec = s["recall_after"]
    for c in range(last, B + 1):
        curve[c] = rec
    return curve


def f1(p, r):
    return 2 * p * r / (p + r) if p + r else 0.0


def patience_points(run, k):
    """Segment the trace into paid steps (each with the free inclusions that follow it); fire the
    rule after k consecutive segments that add no inclusion."""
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
        if dry >= k:
            return e["recall_after"], f1(e["precision_after"], e["recall_after"]), budget - e["budget_after"]
    m = run["metrics"]
    return m["recall"], m["f1"], m["charged_cost"]


BUDGET_RE = re.compile(r"Budget remaining: (\d+)")


def first_refused_stop(run):
    """No-stop arm: (recall, f1, spend) at the agent's first STOP request with budget left, read from
    the logged turns, or None if it never asked to stop early. The point is the last trace row at
    that budget, so it includes the stop turn's own screening (and any made on the re-ask)."""
    for t in run.get("agent_turns") or []:
        kind = ((t.get("parsed") or {}).get("action") or {}).get("kind")
        m = BUDGET_RE.search(t["messages"][-1]["content"]) if t.get("messages") else None
        if kind == "stop" and m and int(m.group(1)) > 0:
            left = int(m.group(1))
            rows = [s for s in run["trace"] if s["budget_after"] == left]
            if not rows:
                return None
            e = rows[-1]
            return e["recall_after"], f1(e["precision_after"], e["recall_after"]), run["episode"]["budget"] - left
    return None


def per_review(runs_by_review, fn):
    return {rv: tuple(statistics.fmean(x) for x in zip(*[fn(r) for r in rs])) for rv, rs in runs_by_review.items()}


def compare(a, b, i):
    common = sorted(set(a) & set(b))
    diffs = [b[r][i] - a[r][i] for r in common]
    if not diffs:
        return None
    lo, hi = boot_ci(diffs)
    return statistics.fmean(diffs), lo, hi, sum(d > 0 for d in diffs), sum(d < 0 for d in diffs), sign_test(diffs), len(common)


def fmt_cmp(c):
    if c is None:
        return "n/a"
    m, lo, hi, up, dn, p, n = c
    return f"{m:+.3f} [{lo:+.3f}, {hi:+.3f}] {up}/{dn} p={p:.3g} (n={n})"


def probe_section():
    """Stop probe: the agent's own recall estimate at STOP vs its true recall (scale-*-probe dirs)."""
    rows = []
    for split in ("transfer", "eval", "train40"):
        d = RUNS / f"scale-{split}-probe"
        if not d.exists():
            continue
        by_label = defaultdict(list)
        for p in sorted(d.glob(f"*__hybrid__b{B}__r0.json")):
            r = json.loads(p.read_text())
            pr = (r.get("agent_summary") or {}).get("stop_probe") or {}
            if pr.get("estimated_recall_percent") is None:
                continue
            by_label[p.name.split("__")[1]].append((pr["estimated_recall_percent"] / 100, r["metrics"]["recall"],
                                                    pr["budget_left"], pr.get("reason", "")))
        for label, xs in sorted(by_label.items()):
            est, true = [x[0] for x in xs], [x[1] for x in xs]
            early = [x for x in xs if x[2] > 0]
            corr = statistics.correlation(est, true) if len(xs) > 2 and len(set(est)) > 1 else float("nan")
            diffs = [e - t for e, t in zip(est, true)]
            lo, hi = boot_ci(diffs)
            rows.append(f"| {split} | {label} | {len(xs)} | {len(early)} | {statistics.fmean(est):.3f} | "
                        f"{statistics.fmean(true):.3f} | {statistics.fmean(diffs):+.3f} [{lo:+.3f}, {hi:+.3f}] | "
                        f"{sum(d > 0 for d in diffs)}/{len(diffs)} | {corr:.2f} |")
    if not rows:
        return []
    return ["## Stop probe: self-estimated recall at STOP vs true recall (T=0, B=40)", "",
            "| split | model | episodes | stopped early | est. recall | true recall | est − true | overestimates | r |",
            "|---|---|---|---|---|---|---|---|---|", *rows, ""]


POOLED = {  # model -> setting names whose reviews are disjoint (72 reviews in total)
    "Haiku 5.5 (T=0.7x3)": ["Haiku closed transfer (T=0.7x3)", "Haiku closed eval (T=0.7x3)", "Haiku closed train40 (T=0.7x3)"],
    **{m: [f"{m} closed {s} (T=0)" for s in ("transfer", "eval", "train40")]
       for m in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b")},
}


def pooled_section(cache):
    """Per model over all 72 reviews: the stopping decomposition in one table."""
    rows = []
    for model, names in POOLED.items():
        per = defaultdict(dict)  # quantity -> review -> value tuple
        for n in names:
            for k, v in cache.get(n, {}).items():
                per[k].update(v)
        if "agent" not in per:
            continue
        a = per["agent"]
        mean = lambda d, i: statistics.fmean(v[i] for v in d.values())  # noqa: E731
        cells = [model, str(len(a)), f"{mean(a, 0):.3f}", f"{mean(a, 2):.1f}"]
        st = compare(per["at-stop"], per["final"], 0) if per.get("at-stop") else None
        cells.append(f"{len(per.get('at-stop', {}))}" )
        cells.append(fmt_cmp(st))
        cells.append(fmt_cmp(compare(a, per["prompt-only"], 0)) if "prompt-only" in per else "n/a")
        cells.append(fmt_cmp(compare(a, per["prompt-only"], 1)) if "prompt-only" in per else "n/a")
        cells.append(fmt_cmp(compare(per["no-loop"], per["prompt-only"], 0)) if "no-loop" in per else "n/a")
        cells.append(fmt_cmp(compare(per["no-loop"], per["prompt-only"], 1)) if "no-loop" in per else "n/a")
        rows.append("| " + " | ".join(cells) + " |")
    return ["## Pooled over all 72 reviews (closed graph, B=40)", "",
            "Agent recall/spend; same-trajectory recall gain from continuing past the first early STOP (reviews where it "
            "asked to stop early); prompt-only minus agent (recall, F1); prompt-only minus no-loop (recall, F1).", "",
            "| model | reviews | agent recall | agent spend | reviews w/ early STOP | continue − at STOP (recall) | "
            "prompt − agent (recall) | prompt − agent (F1) | prompt − no-loop (recall) | prompt − no-loop (F1) |",
            "|---|---|---|---|---|---|---|---|---|---|", *rows, ""]


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    out.mkdir(parents=True, exist_ok=True)
    cache = {}
    md, curves = ["# Anytime recall and offline stopping rules", "",
                  "Closed graph, B=40. Rules use only observable signals (paid actions, own inclusions).", ""], {}
    for name, arms in SETTINGS.items():
        data = {arm: load(*spec) for arm, spec in arms.items() if (RUNS / spec[0]).exists()}
        data = {a: v for a, v in data.items() if v}
        if "agent" not in data:
            continue
        md += [f"## {name}", ""]
        curves[name] = {}
        cache[name] = {arm: per_review(rb, lambda r: (r["metrics"]["recall"], r["metrics"]["f1"], r["metrics"]["charged_cost"]))
                       for arm, rb in data.items()}
        own = per_review(data["agent"], lambda r: (r["metrics"]["recall"], r["metrics"]["f1"], r["metrics"]["charged_cost"]))
        md += ["| arm / rule | reviews | recall | F1 | spend | recall vs agent | F1 vs agent |", "|---|---|---|---|---|---|---|"]
        rows = [("agent (own stop)", own)]
        for arm in ("no-stop", "prompt-only", "no-loop"):
            if arm in data:
                rows.append((f"{arm} (full)", per_review(data[arm], lambda r: (r["metrics"]["recall"], r["metrics"]["f1"], r["metrics"]["charged_cost"]))))
        for arm in ("no-stop", "prompt-only"):
            if arm in data:
                for k in RULES:
                    rows.append((f"{arm} + patience-{k}", per_review(data[arm], lambda r, k=k: patience_points(r, k))))
        traj = []
        if "no-stop" in data:  # same trajectory: where it asked to stop vs where it ended up
            at_stop, final, asked, total = {}, {}, 0, 0
            for rv, rs in data["no-stop"].items():
                pts = []
                for r in rs:
                    total += 1
                    p = first_refused_stop(r)
                    if p is not None:
                        asked += 1
                        pts.append((p, (r["metrics"]["recall"], r["metrics"]["f1"], r["metrics"]["charged_cost"])))
                if pts:
                    at_stop[rv] = tuple(statistics.fmean(x[0][i] for x in pts) for i in range(3))
                    final[rv] = tuple(statistics.fmean(x[1][i] for x in pts) for i in range(3))
            cache[name]["at-stop"], cache[name]["final"] = at_stop, final
            if at_stop:
                a = [statistics.fmean(v[i] for v in at_stop.values()) for i in range(3)]
                b = [statistics.fmean(v[i] for v in final.values()) for i in range(3)]
                traj = [f"Same trajectory (no-stop arm): asked to stop early in {asked}/{total} episodes. "
                       f"At its first STOP request: recall {a[0]:.3f}, F1 {a[1]:.3f}, spend {a[2]:.1f}; "
                       f"after continuing: recall {b[0]:.3f}, F1 {b[1]:.3f}, spend {b[2]:.1f}. "
                       f"Recall gain {fmt_cmp(compare(at_stop, final, 0))}; F1 {fmt_cmp(compare(at_stop, final, 1))}.", ""]
        for label, pr in rows:
            vals = list(pr.values())
            m = [statistics.fmean(v[i] for v in vals) for i in range(3)]
            cr = "—" if label.startswith("agent") else fmt_cmp(compare(own, pr, 0))
            cf = "—" if label.startswith("agent") else fmt_cmp(compare(own, pr, 1))
            md.append(f"| {label} | {len(vals)} | {m[0]:.3f} | {m[1]:.3f} | {m[2]:.1f} | {cr} | {cf} |")
        md += [""] + traj
        for arm, rb in data.items():
            cs = [statistics.fmean(c) for c in zip(*[spent_curve(r) for rs in rb.values() for r in rs])]
            curves[name][arm] = cs
        md += ["Anytime recall (mean over episodes) at spend 10/20/30/40: " + "; ".join(
            f"{arm} " + "/".join(f"{curves[name][arm][c]:.3f}" for c in (10, 20, 30, 40)) for arm in curves[name]), ""]
    md += pooled_section(cache) + probe_section()
    (out / "anytime_stopping.md").write_text("\n".join(md) + "\n")
    (out / "anytime.json").write_text(json.dumps(curves))
    print("\n".join(md))


if __name__ == "__main__":
    main()

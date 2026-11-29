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


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    out.mkdir(parents=True, exist_ok=True)
    md, curves = ["# Anytime recall and offline stopping rules", "",
                  "Closed graph, B=40. Rules use only observable signals (paid actions, own inclusions).", ""], {}
    for name, arms in SETTINGS.items():
        data = {arm: load(*spec) for arm, spec in arms.items() if (RUNS / spec[0]).exists()}
        data = {a: v for a, v in data.items() if v}
        if "agent" not in data:
            continue
        md += [f"## {name}", ""]
        curves[name] = {}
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
        for label, pr in rows:
            vals = list(pr.values())
            m = [statistics.fmean(v[i] for v in vals) for i in range(3)]
            cr = "—" if label.startswith("agent") else fmt_cmp(compare(own, pr, 0))
            cf = "—" if label.startswith("agent") else fmt_cmp(compare(own, pr, 1))
            md.append(f"| {label} | {len(vals)} | {m[0]:.3f} | {m[1]:.3f} | {m[2]:.1f} | {cr} | {cf} |")
        md.append("")
        for arm, rb in data.items():
            cs = [statistics.fmean(c) for c in zip(*[spent_curve(r) for rs in rb.values() for r in rs])]
            curves[name][arm] = cs
        md += ["Anytime recall (mean over episodes) at spend 10/20/30/40: " + "; ".join(
            f"{arm} " + "/".join(f"{curves[name][arm][c]:.3f}" for c in (10, 20, 30, 40)) for arm in curves[name]), ""]
    (out / "anytime_stopping.md").write_text("\n".join(md) + "\n")
    (out / "anytime.json").write_text(json.dumps(curves))
    print("\n".join(md))


if __name__ == "__main__":
    main()

"""External benchmark: CLEF TAR 2017 test topics (closed graph, B=40, T=0, one run per review).

    python scripts/clef_models.py OUT_DIR        # writes OUT_DIR/clef_models.md, clef_models.json

Per model: mean recall / F1 / spend per arm and paired comparisons over reviews (bootstrap CI +
exact sign test). Then the floor+patience stopping rule, tuned on SYNERGY+ train40 and frozen
(f=.5, k=3), applied to the prompt-only traces, against the full budget and the agent's own stop.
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

D = "clef-models"
MODELS = ["haiku-5.5", "deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b"]
ARMS = {"agent": ("", "hybrid"), "no-stop": ("-nostop", "hybrid"), "prompt-only": ("-prompt", "hybrid"),
        "no-loop": ("-static", "keyword")}
COMPS = (("no-stop − agent", "agent", "no-stop"), ("prompt − agent", "agent", "prompt-only"),
         ("no-loop − agent", "agent", "no-loop"), ("prompt − no-loop", "no-loop", "prompt-only"))


def metrics(r):
    return r["metrics"]["recall"], r["metrics"]["f1"], r["metrics"]["charged_cost"]


def mean(d, i):
    return statistics.fmean(v[i] for v in d.values())


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    md = ["# External benchmark: CLEF TAR 2017 (30 Cochrane DTA reviews), closed graph, B=40, T=0", ""]
    res = {}
    for tag in MODELS:
        raw = {a: load(D, tag + suf, mode) for a, (suf, mode) in ARMS.items()}
        arms = {a: per_review(v, metrics) for a, v in raw.items() if v}
        if not arms:
            continue
        md += [f"## {tag}", "", "| arm | reviews | recall | F1 | spend |", "|---|---|---|---|---|"]
        for a, d in arms.items():
            md.append(f"| {a} | {len(d)} | {mean(d, 0):.3f} | {mean(d, 1):.3f} | {mean(d, 2):.1f} |")
        md += ["", "| comparison | recall | F1 |", "|---|---|---|"]
        res[tag] = {"arms": {a: [mean(d, i) for i in range(3)] + [len(d)] for a, d in arms.items()}, "cmp": {}}
        for name, a, b in COMPS:
            if a in arms and b in arms:
                cr, cf = compare(arms[a], arms[b], 0), compare(arms[a], arms[b], 1)
                md.append(f"| {name} | {fmt_cmp(cr)} | {fmt_cmp(cf)} |")
                res[tag]["cmp"][name] = [fmt_cmp(cr), fmt_cmp(cf)]
        if "prompt-only" in raw and raw["prompt-only"]:
            rule = per_review(raw["prompt-only"], lambda r: rule_point(r, 0.5, 3))
            full = arms["prompt-only"]
            md += ["", f"Frozen rule f=0.5, k=3 on prompt-only traces: recall {mean(rule, 0):.3f} "
                   f"(full budget {mean(full, 0):.3f}; {mean(rule, 0) / mean(full, 0):.0%} kept), spend "
                   f"{mean(rule, 2):.1f} vs {mean(full, 2):.1f}; rule − full {fmt_cmp(compare(full, rule, 0))}"
                   + (f"; rule − agent's own stop {fmt_cmp(compare(arms['agent'], rule, 0))}" if "agent" in arms else "")]
            res[tag]["rule"] = [mean(rule, i) for i in range(3)]
        md.append("")
    (out / "clef_models.md").write_text("\n".join(md) + "\n")
    (out / "clef_models.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

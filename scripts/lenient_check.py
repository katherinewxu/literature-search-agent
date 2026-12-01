"""Is the remaining recall gap the agent's inclusion threshold? (held-out 32 reviews, B=40, T=0)

    python scripts/lenient_check.py OUT_DIR    # writes OUT_DIR/lenient_check.md, lenient_check.json

Arm: the prompt-only agent plus an "include when in doubt" rule (runs/scale-{split}-lenient,
label <tag>-prompt-lenient). Compared paired over reviews with the same model's prompt-only arm
(T=0; for Haiku its T=0 prompt-only run) and its no-loop list (Haiku: T=0.7 mean of three runs).
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from anytime_stopping import compare, fmt_cmp, load, per_review  # noqa: E402
from workshop_checks import LOGGED, arm  # noqa: E402


def m(r):
    x = r["metrics"]
    return x["recall"], x["precision"], x["f1"], x["included_count"], x["charged_cost"]


def mean(d, i):
    return statistics.fmean(v[i] for v in d.values()) if d else float("nan")


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    md = ["# Lenient inclusion (held-out 32 reviews, B=40, T=0)", "",
          "| model | arm | reviews | recall | precision | F1 | included | spend |", "|---|---|---|---|---|---|---|---|"]
    cmp_rows, res = [], {}
    for model, splits in LOGGED.items():
        len_runs = {}
        for split, (_, p, _tt) in splits.items():
            len_runs.update(load(f"scale-{split}-lenient", f"{p}-prompt-lenient", "hybrid"))
        if not len_runs:
            continue
        t1 = "" if model == "Haiku 5.5" else None
        arms = {"lenient": per_review(len_runs, m), "prompt-only": per_review(arm(model, "-prompt", t=t1), m),
                "agent": per_review(arm(model, ""), m), "no-loop": per_review(arm(model, "-static", mode="keyword"), m)}
        common = set(arms["lenient"])
        res[model] = {}
        for a, d in arms.items():
            d = {rv: v for rv, v in d.items() if rv in common}
            md.append(f"| {model} | {a} | {len(d)} | " + " | ".join(f"{mean(d, i):.3f}" for i in range(3))
                      + f" | {mean(d, 3):.1f} | {mean(d, 4):.1f} |")
            res[model][a] = [mean(d, i) for i in range(5)]
        for base in ("prompt-only", "no-loop"):
            cmp_rows.append(f"| {model} | lenient − {base} | {fmt_cmp(compare(arms[base], arms['lenient'], 0))} | "
                            f"{fmt_cmp(compare(arms[base], arms['lenient'], 2))} |")
            res[model][f"vs {base}"] = {"recall": compare(arms[base], arms["lenient"], 0),
                                        "f1": compare(arms[base], arms["lenient"], 2)}
    md += ["", "| model | comparison | recall | F1 |", "|---|---|---|---|", *cmp_rows]
    (out / "lenient_check.md").write_text("\n".join(md) + "\n")
    (out / "lenient_check.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

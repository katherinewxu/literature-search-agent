"""List first, then agent, against the list, the prompted agent and the agent (docs/final/list_first_plan.md).

    python scripts/list_first_analysis.py OUT_DIR     # writes OUT_DIR/list_first.md (no API spend)

Closed graph, 32 held-out reviews, B=40; Haiku T=0.7 x3, other models T=0. Also checks that every
list-first episode equals its no-loop run up to the handoff, and splits eligible studies into
found / rejected / never shown.
"""
import statistics
import sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import free_checks as fc  # noqa: E402
from anytime_stopping import compare, fmt_cmp, load, per_review  # noqa: E402
from collections import defaultdict  # noqa: E402
from failure_modes import final_split  # noqa: E402
from final_runs import m, mean  # noqa: E402

ARMS = {"agent": ("", "hybrid"), "prompt-only": ("-prompt", "hybrid"), "no-loop": ("-static", "keyword"),
        "list-first": ("-listfirst", "hybrid"), "list-first lenient": ("-listfirst-lenient", "hybrid")}
COMPS = [("list-first", "no-loop"), ("list-first", "prompt-only"), ("list-first", "agent"),
         ("list-first lenient", "no-loop"), ("list-first lenient", "list-first")]
key = lambda e: (e["action"], e["result_ids"], e["included_ids"], e["budget_after"])


def prefix_ok(run, base):
    left = run["agent_summary"]["handoff_budget"]
    if left is None:
        return None
    # Events before the handoff: everything up to the last event the list phase produced.
    n = 0
    for e in run["trace"]:
        if e["action"]["kind"] == "search":
            n += 1
        if n == 17 or e["budget_after"] < left or e["action"]["kind"] in {"stop", "exclude", "read", "expand_refs", "expand_citers", "noop"}:
            break
        i = run["trace"].index(e)
        if i >= len(base["trace"]):
            return False
        if key(e) != key(base["trace"][i]):
            # an inclusion made by the agent right after the handoff is not part of the prefix
            return n == 16 and e["action"]["kind"] == "include" and e["budget_after"] == left
    return True


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    md = ["# List first, then agent (closed graph, 32 held-out reviews, B=40)", "",
          "Plan: `docs/final/list_first_plan.md`. Outside the 61-test Holm family; exploratory.", ""]
    S = {"haiku-5.5": (["ext-transfer-ablation", "synergy-v3-ablation"], "-t07", 3)}
    for tag in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b"):
        S[tag] = (["scale-transfer-models", "scale-eval-models"], "", 1)
    for tag, (dirs, t, reps) in S.items():
        raw = {}
        for a, (suf, mode) in ARMS.items():
            new = a.startswith("list-first")
            d = {}
            for x in (["scale-transfer-listfirst", "scale-eval-listfirst"] if new else dirs):
                d.update(load(x, f"{tag}{suf}{t}", mode))
            raw[a] = d
        counts = {a: (len(d), sum(len(v) for v in d.values())) for a, d in raw.items()}
        md += [f"## {tag}", ""]
        if any(c != (32, 32 * reps) for c in counts.values()):
            md += [f"INCOMPLETE (reviews, runs): {counts}. Comparisons below use reviews complete in every arm.", ""]
            full = set.intersection(*({rv for rv, v in d.items() if len(v) == reps} for d in raw.values()))
            raw = {a: {rv: v for rv, v in d.items() if rv in full} for a, d in raw.items()}
            if not full:
                continue
        arms = {a: per_review(v, m) for a, v in raw.items()}
        md += ["| arm | reviews | recall | precision | F1 | included | spend | found | rejected | never shown | USD per episode |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
        for a, d in arms.items():
            s = per_review(raw[a], final_split)
            md.append(f"| {a} | {len(d)} | " + " | ".join(f"{mean(d, i):.3f}" for i in (0, 3, 1)) + f" | {mean(d, 4):.1f} | {mean(d, 2):.1f} | "
                      + " | ".join(f"{mean(s, i):.3f}" for i in range(3)) + " | "
                      + ("" if a.startswith("list-first") else f"{statistics.fmean(cost(r, dirs, tag + ARMS[a][0] + t) for rs in raw[a].values() for r in rs):.4f}") + " |")
        md += ["", "| comparison | recall | F1 |", "|---|---|---|"]
        for b, a in COMPS:
            md.append(f"| {b} − {a} | {fmt_cmp(compare(arms[a], arms[b], 0))} | {fmt_cmp(compare(arms[a], arms[b], 1))} |")
        ok = []
        for a in ("list-first", "list-first lenient"):
            for rv, rs in raw[a].items():
                base = {r["matrix"]["repeat"]: r for r in raw["no-loop"][rv]}
                ok += [prefix_ok(r, base[r["matrix"]["repeat"]]) for r in rs]
        errs = sum(bool(r["agent_errors"]) for a in ("list-first", "list-first lenient") for rs in raw[a].values() for r in rs)
        md += ["", f"Same as the no-loop run up to the handoff: {sum(x is True for x in ok)}/{len(ok)} episodes. "
               f"Episodes with a model error: {errs}/{len(ok)}.", ""]
    (out / "list_first.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def cost(run, dirs, label):
    d = next(x for x in dirs if (fc.config_for(x, label) is not None)) if any(fc.config_for(x, label) for x in dirs) else dirs[0]
    return fc.run_cost(run, d, label, defaultdict(int))


if __name__ == "__main__":
    main()

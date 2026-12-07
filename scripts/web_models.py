"""Live-web stopping ablation for DeepSeek V4.1 Flash and GPT-6 Luna (transfer 24 + eval 8, T=0, B=40).

    python scripts/web_models.py OUT_DIR       # writes OUT_DIR/web_models.md

Per model: mean recall / F1 / spend per arm, then paired comparisons over reviews
(prompt - agent, no-stop - agent, prompt - no-loop), bootstrap CI + exact sign test.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from anytime_stopping import compare, fmt_cmp  # noqa: E402
from web_robust import RUNS  # noqa: E402

DIRS = ["scale-web-transfer-models", "scale-web-eval-models"]
MODELS = ["deepseek-v4.1-flash", "gpt-6-luna"]
ARMS = {"agent": ("", "hybrid"), "no-stop": ("-nostop", "hybrid"), "prompt-only": ("-prompt", "hybrid"),
        "no-loop": ("-static", "keyword")}


def load(tag, suffix, mode):
    out = {}
    for d in DIRS:
        for p in sorted((RUNS / d).glob(f"*__{tag}{suffix}__{mode}__b40__r0.json")):
            r = json.loads(p.read_text())
            m = r["metrics"]
            out[r["episode"]["review_id"]] = (m["recall"], m["f1"], m["charged_cost"])
    return out


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    md = ["# Live-web stopping ablation, DeepSeek V4.1 Flash and GPT-6 Luna", "",
          "Live OpenAlex, original web environment, B=40, T=0, transfer 24 + eval 8.", ""]
    for tag in MODELS:
        arms = {a: load(tag, *spec) for a, spec in ARMS.items()}
        if any(len(d) < 32 for d in arms.values()):  # partial arms cover different reviews
            md += [f"## {tag}", "", "Incomplete (" + ", ".join(f"{a} {len(d)}/32" for a, d in arms.items())
                   + "): not analysed.", ""]
            continue
        md += [f"## {tag}", "", "| arm | reviews | recall | F1 | spend |", "|---|---|---|---|---|"]
        for a, d in arms.items():
            if d:
                md.append(f"| {a} | {len(d)} | {statistics.fmean(v[0] for v in d.values()):.3f} | "
                          f"{statistics.fmean(v[1] for v in d.values()):.3f} | {statistics.fmean(v[2] for v in d.values()):.1f} |")
        md += ["", "| comparison | recall | F1 |", "|---|---|---|"]
        for name, a, b in (("no-stop − agent", "agent", "no-stop"), ("prompt − agent", "agent", "prompt-only"),
                           ("prompt − no-loop", "no-loop", "prompt-only"), ("no-loop − agent", "agent", "no-loop")):
            if arms[a] and arms[b]:
                md.append(f"| {name} | {fmt_cmp(compare(arms[a], arms[b], 0))} | {fmt_cmp(compare(arms[a], arms[b], 1))} |")
        md.append("")
    (out / "web_models.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

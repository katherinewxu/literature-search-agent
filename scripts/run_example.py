"""Run the paper's arms on one real evaluation review and print the comparison table.

    python scripts/run_example.py            # replay the recorded model replies: no API key, no network
    python scripts/run_example.py --live     # call the model instead (OpenRouter; needs MODEL_API_KEY)

Replay runs the real environment, retriever and agents; only the model's replies come from
examples/eval_review/llm_cache.jsonl. The result is checked against the runs behind the report.
--live uses fresh replies, so numbers differ a little from the recorded ones; it stops at --cap USD.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from litsearch.llm import SpendCapReached  # noqa: E402
from litsearch.matrix import run_matrix  # noqa: E402

NAMES = {"haiku-5.5-t07": "agent", "haiku-5.5-nostop-t07": "agent, STOP rejected",
         "haiku-5.5-prompt-t07": "agent, 'use full budget' prompt",
         "haiku-5.5-prompt-rule-t07": "  + stopping rule (f=.5, k=3)",
         "haiku-5.5-prompt-lenient": "  + 'when in doubt, include' (T=0)",
         "haiku-5.5-static-t07": "no-loop query list"}
METRICS = ("recall", "precision", "f1", "included_count", "charged_cost")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--example", type=Path, default=ROOT / "examples" / "eval_review")
    ap.add_argument("--output", type=Path, default=ROOT / "runs" / "example")
    ap.add_argument("--live", action="store_true", help="call the model instead of replaying recorded replies")
    ap.add_argument("--repeats", type=int, help="repeats per arm (default: 3 in replay, 1 with --live)")
    ap.add_argument("--cap", type=float, default=0.50, help="spending cap in USD for --live (default 0.50)")
    args = ap.parse_args()
    if args.live and not os.environ.get("MODEL_API_KEY"):
        sys.exit("--live needs MODEL_API_KEY (an OpenRouter key). Without it, run the replay: drop --live.")
    cfg = json.loads((args.example / "config.json").read_text())
    expected = json.loads((args.example / "expected.json").read_text())
    out = args.output / ("live" if args.live else "replay")
    repeats = args.repeats or (1 if args.live else 3)

    with tempfile.TemporaryDirectory() as tmp:
        cache = out / "llm_cache" if args.live else Path(tmp) / "cache"
        cache.mkdir(parents=True, exist_ok=True)
        if not args.live:
            for line in (args.example / "llm_cache.jsonl").open(encoding="utf-8"):
                row = json.loads(line)
                (cache / f"{row.pop('key')}.json").write_text(json.dumps(row), encoding="utf-8")
        for a in cfg["agents"]:
            a["repeats"] = min(int(a.get("repeats", 1)), repeats)
            # Replay: a cap of 0 refuses any real call, so a missing reply is an error, never a purchase.
            ledger = out / "spend.jsonl" if args.live else Path(tmp) / "spend.jsonl"
            a.update(cache_dir=str(cache), spend_ledger=str(ledger), spend_cap_usd=args.cap if args.live else 0.0)
        cfg.update(data_dir=str(args.example / "data"), output_dir=str(out))
        path = Path(tmp) / "config.json"
        path.write_text(json.dumps(cfg))
        try:
            paths = run_matrix(path, workers=4 if args.live else 1)
        except SpendCapReached as exc:
            sys.exit(f"stopped at the spending cap: {exc}" if args.live else
                     "replay needed a model reply that was not recorded; the code or example data has changed")

    rows, same = defaultdict(list), 0
    for p in paths:
        run = json.loads(p.read_text())
        rows[run["matrix"]["label"]].append(run["metrics"])
        same += p.name in expected and all(abs(run["metrics"][k] - v) < 1e-9 for k, v in expected[p.name].items())
    m0 = next(iter(rows.values()))[0]
    print(f"\nReview {cfg['reviews'][0]}: {m0['gold_count']} included studies to find, budget 40 calls, "
          f"Claude Haiku 5.5, mean of up to {repeats} run(s)\n")
    print(f"{'arm':<36}{'recall':>8}{'prec.':>8}{'F1':>8}{'incl.':>8}{'spent':>8}")
    for label, name in NAMES.items():
        if rows.get(label):
            v = [statistics.fmean(m[k] for m in rows[label]) for k in METRICS]
            print(f"{name:<36}{v[0]:>8.3f}{v[1]:>8.3f}{v[2]:>8.3f}{v[3]:>8.1f}{v[4]:>8.1f}")
    print(f"\nTraces: {out}")
    if args.live:
        spent = sum(json.loads(x)["usd"] for x in (out / "spend.jsonl").read_text().splitlines() if x.strip())
        print(f"Spent on model calls in this directory: ${spent:.3f}")
        return
    print(f"Episodes identical to the recorded runs behind the report: {same}/{len(paths)}")
    sys.exit(0 if same == len(paths) else 1)


if __name__ == "__main__":
    main()

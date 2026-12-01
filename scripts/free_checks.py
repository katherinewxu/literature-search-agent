"""Reviewer checks computed from logged runs (no API spend). Run on FarmShare (gold lives there).

    python scripts/free_checks.py OUT_DIR      # writes OUT_DIR/free_checks.md, free_checks.json

1. Equal spend. The no-loop baseline screens each search batch as it arrives and cycles through
   queries written up front, so its trace cut at spend s is the no-loop run at budget s (same
   queries, same order, same screening calls). For every agent run we cut the same review's no-loop
   runs at the agent's own spend and compare recall and F1 paired over reviews.
2. The frozen stopping rule (f=.5, k=3, tuned on train40 prompt-only traces at B=40) applied
   without retuning to full-budget no-stop traces it was never tuned on: B=20, the live web, and
   the trained 1.7B model. Compared with the full budget and with the agent's own stop.
3. LLM cost per episode in dollars, from OpenRouter's reported cost in the response cache (the
   cache key is rebuilt from the logged messages and the run's config); turns not found in the
   cache are priced from character counts (4 chars/token) at the config's list price.
4. Holm correction over every secondary (not pre-registered) sign test the report cites.
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anytime_stopping import SETTINGS, compare, first_refused_stop, fmt_cmp, per_review  # noqa: E402
from web_robust import RUNS  # noqa: E402

from litsearch.stoprule import rule_point  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CACHE = RUNS.parent / "cache" / "llm"
F, K = 0.5, 3
MODELS = {"Haiku 5.5": "Haiku closed {s} (T=0.7x3)",
          **{m: f"{m} closed {{s}} (T=0)" for m in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b")}}
ALL, HELD = ("transfer", "eval", "train40"), ("transfer", "eval")


def load(d, label, mode, b=40):
    out = defaultdict(list)
    for p in sorted((RUNS / d).glob(f"*__{label}__{mode}__b{b}__r*.json")):
        r = json.loads(p.read_text())
        out[r["episode"]["review_id"]].append(r)
    return out


def gather(model, splits, arm):
    out = {}
    for s in splits:
        key = MODELS[model].format(s=s)
        if key in SETTINGS:
            out.update(load(*SETTINGS[key][arm]))
    return out


def f1(p, r):
    return 2 * p * r / (p + r) if p + r else 0.0


def at_spend(run, s):
    """(recall, F1) of a run after spending s calls (last trace row with spend <= s)."""
    b, rec, f = run["episode"]["budget"], 0.0, 0.0
    for e in run["trace"]:
        if b - e["budget_after"] > s:
            break
        rec, f = e["recall_after"], f1(e["precision_after"], e["recall_after"])
    return rec, f


def metrics(r):
    m = r["metrics"]
    return m["recall"], m["f1"], m["charged_cost"]


def equal_spend(agent, noloop):
    """Per review: agent (recall, F1, spend) and no-loop cut at each agent run's spend."""
    a, n = {}, {}
    for rv, runs in agent.items():
        if rv not in noloop:
            continue
        pts = [at_spend(nl, r["metrics"]["charged_cost"]) for r in runs for nl in noloop[rv]]
        a[rv] = tuple(statistics.fmean(x) for x in zip(*[metrics(r) for r in runs]))
        n[rv] = tuple(statistics.fmean(x) for x in zip(*pts))
    return a, n


def mean(d, i):
    return statistics.fmean(v[i] for v in d.values()) if d else float("nan")


# ---------- cost ----------
_CONFIGS = None


def config_for(run_dir, label):
    global _CONFIGS
    if _CONFIGS is None:
        _CONFIGS = {}
        for p in (ROOT / "configs").rglob("*.json"):
            try:
                c = json.loads(p.read_text())
            except Exception:
                continue
            if not isinstance(c, dict):
                continue
            od = Path(str(c.get("output_dir", ""))).name
            for a in c.get("agents") or []:
                if isinstance(a, dict) and a.get("label"):
                    _CONFIGS.setdefault((od, a["label"]), a)
    return _CONFIGS.get((run_dir, label))


def run_cost(run, run_dir, label, stats):
    cfg = config_for(run_dir, label) or {}
    summ = run.get("agent_summary") or {}
    model = cfg.get("model") or summ.get("backend_model")
    price = cfg.get("price_per_mtok") or [0, 0]
    temp, seed = summ.get("temperature", cfg.get("temperature", 0.0)), summ.get("seed")
    usd = 0.0
    for t in run.get("agent_turns") or []:
        msgs = t.get("messages") or []
        suffix = cfg.get("system_suffix", "")
        if suffix and msgs and msgs[0]["role"] == "system":
            msgs = [{**msgs[0], "content": msgs[0]["content"] + suffix}, *msgs[1:]]
        payload = {"model": model, "messages": msgs, "temperature": temp,
                   "max_tokens": int(cfg.get("max_tokens", 600)), **(cfg.get("extra_body") or {})}
        if seed is not None:
            payload["seed"] = seed
        key = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        p = CACHE / f"{key}.json"
        cost = None
        if p.exists():
            cost = (json.loads(p.read_text()).get("usage") or {}).get("cost")
        if cost is not None:
            stats["hit"] += 1
            usd += float(cost)
        else:
            stats["miss"] += 1
            pin = sum(len(m["content"]) for m in msgs) / 4
            pout = len(t.get("response") or "") / 4
            usd += (pin * price[0] + pout * price[1]) / 1e6
    return usd


# ---------- Holm ----------
def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    res, tests = {}, []  # tests: (name, compare tuple)
    md = ["# Reviewer checks from logged runs (no API spend)", ""]

    # 1. equal spend
    md += ["## 1. Agent vs no-loop at equal spend", "",
           "No-loop cut at each agent run's own spend (its trace at budget s equals a no-loop run at budget s).", "",
           "| setting | arm | reviews | arm recall | arm spend | no-loop recall at that spend | no-loop recall at B | "
           "arm − no-loop@spend (recall) | arm − no-loop@spend (F1) |", "|---|---|---|---|---|---|---|---|---|"]
    res["equal_spend"] = {}
    cells = [(m, ALL, arm) for m in MODELS for arm in ("agent", "prompt-only")]
    for model, splits, arm in cells:
        ag, nl = gather(model, splits, arm), gather(model, splits, "no-loop")
        a, n = equal_spend(ag, nl)
        full = per_review({rv: nl[rv] for rv in a}, metrics)
        cr, cf = compare(n, a, 0), compare(n, a, 1)
        name = f"{model}, closed, all 72"
        md.append(f"| {name} | {arm} | {len(a)} | {mean(a, 0):.3f} | {mean(a, 2):.1f} | {mean(n, 0):.3f} | "
                  f"{mean(full, 0):.3f} | {fmt_cmp(cr)} | {fmt_cmp(cf)} |")
        res["equal_spend"][f"{name}|{arm}"] = {"arm": mean(a, 0), "spend": mean(a, 2), "noloop_at_spend": mean(n, 0),
                                               "noloop_full": mean(full, 0), "d_recall": cr and cr[0], "d_f1": cf and cf[0]}
        tests.append((f"equal spend: {model} {arm} − no-loop@spend, recall", cr))
        tests.append((f"equal spend: {model} {arm} − no-loop@spend, F1", cf))
    web = [("Haiku, live web, transfer", ("ext-transfer-web-r5", "haiku-5.5", "hybrid"),
            ("ext-transfer-web-prompt", "haiku-5.5-prompt", "hybrid"), ("ext-transfer-web-static", "haiku-5.5-static", "keyword")),
           ("Haiku, live web, eval", ("synergy-v3-web-r5", "haiku-5.5", "hybrid"),
            ("synergy-v3-web-prompt", "haiku-5.5-prompt", "hybrid"), ("synergy-v3-web-static", "haiku-5.5-static", "keyword")),
           ("Sonnet, live web, eval", ("synergy-v3-web-r5", "sonnet-5.5", "hybrid"), None,
            ("synergy-v3-web-static", "sonnet-5.5-static", "keyword"))]
    for name, ag_c, pr_c, nl_c in web:
        nl = load(*nl_c)
        for arm, c in (("agent", ag_c), ("prompt-only", pr_c)):
            if c is None:
                continue
            a, n = equal_spend(load(*c), nl)
            if not a:
                continue
            full = per_review({rv: nl[rv] for rv in a}, metrics)
            cr, cf = compare(n, a, 0), compare(n, a, 1)
            md.append(f"| {name} | {arm} | {len(a)} | {mean(a, 0):.3f} | {mean(a, 2):.1f} | {mean(n, 0):.3f} | "
                      f"{mean(full, 0):.3f} | {fmt_cmp(cr)} | {fmt_cmp(cf)} |")
            res["equal_spend"][f"{name}|{arm}"] = {"arm": mean(a, 0), "spend": mean(a, 2), "noloop_at_spend": mean(n, 0),
                                                   "noloop_full": mean(full, 0), "d_recall": cr and cr[0], "d_f1": cf and cf[0]}
            tests.append((f"equal spend: {name} {arm} − no-loop@spend, recall", cr))

    # 2. frozen rule on new conditions
    md += ["", f"## 2. Frozen rule (f={F}, k={K}) on conditions it was not tuned on", "",
           "Applied offline to full-budget no-stop traces (single runs, T=0).", "",
           "| condition | reviews | full-budget recall | rule recall | kept | full spend | rule spend | own-stop recall | "
           "own-stop spend | rule − own stop (recall) | rule − full (recall) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    res["rule"] = {}
    conds = []
    for b in (20, 40):
        conds += [(f"Haiku closed transfer B={b}", ("ext-transfer-nostop", "haiku-5.5-nostop", "hybrid", b),
                   ("ext-transfer-api-r4", "haiku-5.5", "hybrid", b)),
                  (f"Haiku closed eval B={b}", ("synergy-v3-nostop", "haiku-5.5-nostop", "hybrid", b),
                   ("synergy-v3-api-r4", "haiku-5.5", "hybrid", b)),
                  (f"Qwen3-1.7B GRPO transfer B={b}", ("ext-transfer-nostop-qwen", "qwen3-1.7b-grpo-nostop", "hybrid", b),
                   ("ext-transfer-small-r4", "qwen3-1.7b-grpo", "hybrid", b)),
                  (f"Qwen3-1.7B GRPO eval B={b}", ("synergy-v3-nostop-qwen", "qwen3-1.7b-grpo-nostop", "hybrid", b),
                   ("synergy-v3-small-trained-r4", "qwen3-1.7b-grpo", "hybrid", b))]
    conds += [("Haiku live web transfer B=40", ("ext-transfer-web-nostop", "haiku-5.5-nostop", "hybrid", 40),
               ("ext-transfer-web-r5", "haiku-5.5", "hybrid", 40)),
              ("Haiku live web eval B=40", ("synergy-v3-web-nostop", "haiku-5.5-nostop", "hybrid", 40),
               ("synergy-v3-web-r5", "haiku-5.5", "hybrid", 40))]
    for name, ns_c, own_c, in conds:
        ns, own_runs = load(*ns_c), load(*own_c)
        if not ns:
            md.append(f"| {name} | 0 | (no runs found) |||||||||")
            continue
        full = per_review(ns, metrics)
        rule = per_review(ns, lambda r: rule_point(r, F, K))
        own = per_review(own_runs, metrics)
        common = {rv: rule[rv] for rv in rule if rv in own}
        c_own, c_full = compare(own, common, 0), compare(full, rule, 0)
        kept = mean(rule, 0) / mean(full, 0) if mean(full, 0) else float("nan")
        md.append(f"| {name} | {len(rule)} | {mean(full, 0):.3f} | {mean(rule, 0):.3f} | {kept:.0%} | {mean(full, 2):.1f} | "
                  f"{mean(rule, 2):.1f} | {mean({rv: own[rv] for rv in common}, 0):.3f} | "
                  f"{mean({rv: own[rv] for rv in common}, 2):.1f} | {fmt_cmp(c_own)} | {fmt_cmp(c_full)} |")
        res["rule"][name] = {"full": mean(full, 0), "rule": mean(rule, 0), "kept": kept, "full_spend": mean(full, 2),
                             "rule_spend": mean(rule, 2), "own": mean({rv: own[rv] for rv in common}, 0),
                             "d_own": c_own and c_own[0]}
        tests.append((f"rule − own stop: {name}", c_own))

    # 3. cost
    md += ["", "## 3. LLM cost per episode (USD), held-out 32 reviews", "",
           "| model | agent $ | prompt-only $ | no-loop $ | agent recall/$ | prompt-only recall/$ | no-loop recall/$ |",
           "|---|---|---|---|---|---|---|"]
    res["cost"], stats = {}, {"hit": 0, "miss": 0}
    for model in MODELS:
        row = {}
        for arm in ("agent", "prompt-only", "no-loop"):
            costs, recs = [], []
            for s in HELD:
                d, label, mode = SETTINGS[MODELS[model].format(s=s)][arm]
                for runs in load(d, label, mode).values():
                    for r in runs:
                        costs.append(run_cost(r, d, label, stats))
                        recs.append(r["metrics"]["recall"])
            row[arm] = (statistics.fmean(costs), statistics.fmean(recs)) if costs else (float("nan"), float("nan"))
        md.append(f"| {model} | " + " | ".join(f"{row[a][0]:.4f}" for a in ("agent", "prompt-only", "no-loop")) + " | "
                  + " | ".join(f"{row[a][1] / row[a][0]:.0f}" for a in ("agent", "prompt-only", "no-loop")) + " |")
        res["cost"][model] = {a: {"usd": row[a][0], "recall": row[a][1]} for a in row}
    md.append(f"\nCache-priced turns: {stats['hit']}; estimated from characters: {stats['miss']}.")

    # 4. secondary tests the report cites, then Holm over all of them
    for model in MODELS:
        agent, prompt, noloop = (per_review(gather(model, ALL, a), metrics) for a in ("agent", "prompt-only", "no-loop"))
        tests.append((f"prompt − agent recall: {model} (72)", compare(agent, prompt, 0)))
        tests.append((f"prompt − no-loop recall: {model} (72)", compare(noloop, prompt, 0)))
        tests.append((f"prompt − no-loop F1: {model} (72)", compare(noloop, prompt, 1)))
        ns = gather(model, ALL, "no-stop")
        first = per_review(ns, lambda r: (first_refused_stop(r) or metrics(r)))
        tests.append((f"continue past STOP recall: {model} (72)", compare(first, per_review(ns, metrics), 0)))
        held_full = gather(model, HELD, "prompt-only")
        tests.append((f"rule − own stop (B=40 held-out): {model}",
                      compare(per_review(gather(model, HELD, "agent"), metrics),
                              per_review(held_full, lambda r: rule_point(r, F, K)), 0)))
    for model, (pfx, tt) in {"Haiku 5.5": ("haiku-5.5", "-t07"), **{m: (m, "") for m in
                             ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b")}}.items():
        p2 = {}
        for s in HELD:
            p2.update(load(f"scale-{s}-prompt2", f"{pfx}-prompt2", "hybrid"))
        if p2:
            tests.append((f"wording 2 − agent recall: {model} (32)",
                          compare(per_review(gather(model, HELD, "agent"), metrics), per_review(p2, metrics), 0)))
    t = {a: per_review(load(*SETTINGS["Haiku closed transfer (T=0.7x3)"][a]), metrics)
         for a in ("agent", "no-stop", "prompt-only", "no-loop")}
    tests += [("Haiku transfer T07: no-stop − agent recall", compare(t["agent"], t["no-stop"], 0)),
              ("Haiku transfer T07: prompt − agent recall", compare(t["agent"], t["prompt-only"], 0)),
              ("Haiku transfer T07: prompt − no-stop recall", compare(t["no-stop"], t["prompt-only"], 0)),
              ("Haiku transfer T07: no-stop − no-loop F1", compare(t["no-loop"], t["no-stop"], 1))]
    for name, ag_c, pr_c, _ in web[:2]:
        tests.append((f"{name}: prompt − agent recall",
                      compare(per_review(load(*ag_c), metrics), per_review(load(*pr_c), metrics), 0)))

    tests = [(n, c) for n, c in tests if c is not None]
    adj = holm([c[5] for _, c in tests])
    md += ["", f"## 4. Holm correction over {len(tests)} secondary sign tests", "",
           "| test | mean diff | up/down | n | p | Holm p | significant at .05 after Holm |", "|---|---|---|---|---|---|---|"]
    res["holm"] = []
    for (n, c), a in zip(tests, adj):
        md.append(f"| {n} | {c[0]:+.3f} | {c[3]}/{c[4]} | {c[6]} | {c[5]:.3g} | {a:.3g} | {'yes' if a < .05 else 'no'} |")
        res["holm"].append({"test": n, "diff": c[0], "p": c[5], "holm_p": a})
    out.mkdir(parents=True, exist_ok=True)
    (out / "free_checks.md").write_text("\n".join(md) + "\n")
    (out / "free_checks.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

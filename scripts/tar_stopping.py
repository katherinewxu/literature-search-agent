"""Stopping rules from technology-assisted review (TAR), applied offline to the agents' traces.

    python scripts/tar_stopping.py OUT_DIR       # writes OUT_DIR/tar_stopping.md, tar_stopping.json

TAR rules watch a gain curve: documents screened (x) against relevant documents found (y). We map
an agent episode onto that curve at the end of every paid step:
  x = unique papers the agent has been shown so far (seeds, search and expansion results, reads),
  y = papers the agent has included so far (its own screening decisions; gold is never used),
and apply each rule to the full-budget traces of the prompt-only arm, exactly as for our
floor + patience rule (scripts/stopping_rule.py). Because every rule depends only on the past,
truncating where it first fires is what an environment enforcing it online would produce.

Rules (canonical parameters where the literature fixes them; otherwise a grid tuned on train40):
  knee      Cormack & Grossman (2016): knee i of the gain curve up to s (max distance from the chord),
            slope ratio rho = (y_i / x_i) / ((y_s - y_i + 1) / (x_s - x_i)); stop when
            rho >= 156 - min(y_s, 150) and x_s >= 1000 (canonical), or rho >= r and x_s >= m (tuned).
  hypergeom Callaghan & Mueller-Hansen (2020): treat the last n screened papers as a random sample
            of those not screened before them; stop when H0 "recall < tau" is rejected at alpha
            for some n (tau=.95, alpha=.05 canonical). Needs the collection size (pool size here).
  rate      point-process rule in the spirit of Stevenson & Bin-Hezam (2023): fit an exponentially
            decaying inclusion rate per screened paper by maximum likelihood, extrapolate the
            remaining inclusions over the unscreened pool, stop when estimated recall >= tau.
  no-rel-h  stop after h consecutive screened papers with no inclusion (a common TAR heuristic).
  ours      floor f + patience k (f=.5, k=3), for reference.
The "oracle" variants feed the same rules gold relevance of the screened papers instead of the
agent's inclusions (a perfect human screener, as TAR assumes); they are an upper bound on what
better screening labels would buy, not a deployable rule. Outcome is always the agent's own
inclusion set at the stopping point.

Selection on train40 (per rule family): the cheapest parameter setting keeping >= 97% of
full-budget recall on average over the four models; then frozen and tested on transfer + eval.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anytime_stopping import compare, fmt_cmp, per_review  # noqa: E402
from stopping_rule import MODELS, TEST, TRAIN, gather  # noqa: E402

from litsearch.environment import allowed_ids_for  # noqa: E402
from litsearch.store import CorpusStore  # noqa: E402
from litsearch.stoprule import rule_point  # noqa: E402

RETAIN = 0.97
OURS = (0.5, 3)


# ---------------------------------------------------------------- gain curve per episode
@lru_cache(maxsize=None)
def _store(data_dir):
    return CorpusStore.load(data_dir)


_POOL: dict[tuple[str, str], tuple[int, frozenset]] = {}


def pool_info(run):
    d, rid = run["matrix"]["data_dir"], run["episode"]["review_id"]
    if (d, rid) not in _POOL:
        st = _store(d)
        rv = st.review(rid)
        _POOL[(d, rid)] = (len(allowed_ids_for(st, rv)), frozenset(rv.gold_ids))
    return _POOL[(d, rid)]


def curve(run, oracle=False):
    """Points at the end of each paid step: (x seen, y found, spend, recall, f1)."""
    budget = run["episode"]["budget"]
    N, gold = pool_info(run)
    seen: set[str] = set()
    pts, cur = [], None
    for s in run["trace"]:
        if s["charged_cost"] > 0 and cur is not None:
            pts.append(cur)
        seen.update(s.get("result_ids") or [])
        a = s["action"]
        if a.get("kind") == "read" and a.get("paper_id"):
            seen.add(a["paper_id"])
        y = len(seen & gold) if oracle else len(s["included_ids"])
        p, r = s["precision_after"], s["recall_after"]
        cur = (len(seen), y, budget - s["budget_after"], r, 2 * p * r / (p + r) if p + r else 0.0)
    if cur is not None:
        pts.append(cur)
    m = run["metrics"]
    pts[-1] = (*pts[-1][:3], m["recall"], m["f1"])  # final metrics (includes after budget end)
    return pts, N


def first_fire(pts, fires):
    for j, p in enumerate(pts):
        if fires(pts, j):
            return p[3], p[4], p[2]
    p = pts[-1]
    return p[3], p[4], p[2]


# ---------------------------------------------------------------- rules
def knee_rule(rho_min=None, min_x=1000):
    def fires(pts, j):
        xs, ys = pts[j][0], pts[j][1]
        if xs < min_x or xs == 0 or ys == 0:
            return False
        best, ki = -1.0, None
        for i in range(j):  # knee: max distance from chord (0,0)-(xs,ys)
            x, y = pts[i][0], pts[i][1]
            if x == 0 or x >= xs:
                continue
            dist = abs(ys * x - xs * y)
            if dist > best:
                best, ki = dist, i
        if ki is None:
            return False
        xi, yi = pts[ki][0], pts[ki][1]
        if yi == 0:
            return False
        rho = (yi / xi) / ((ys - yi + 1) / (xs - xi))
        need = 156 - min(ys, 150) if rho_min is None else rho_min
        return rho >= need
    return fires


def _log_hyper_cdf(k, N, K, n):
    """log P[X <= k], X ~ Hypergeometric(population N, successes K, draws n)."""
    if K > N or n > N:
        return 0.0
    lo, hi = max(0, n - (N - K)), min(n, K)
    if k < lo:
        return -math.inf
    if k >= hi:
        return 0.0
    def lp(x):
        return (math.lgamma(K + 1) - math.lgamma(x + 1) - math.lgamma(K - x + 1)
                + math.lgamma(N - K + 1) - math.lgamma(n - x + 1) - math.lgamma(N - K - n + x + 1)
                - math.lgamma(N + 1) + math.lgamma(n + 1) + math.lgamma(N - n + 1))
    terms = [lp(x) for x in range(lo, k + 1)]
    m = max(terms)
    return m + math.log(sum(math.exp(t - m) for t in terms))


def hypergeom_rule(N_of, tau=0.95, alpha=0.05):
    def fires(pts, j):
        N = N_of()
        xs, ys = pts[j][0], pts[j][1]
        if ys == 0:
            return False
        for i in range(j - 1, -1, -1):  # window = papers screened after point i
            n = xs - pts[i][0]
            k = ys - pts[i][1]
            if n <= 0:
                continue
            r_before = ys - k
            K = math.floor(ys / tau - r_before) + 1  # fewest relevant left at window start under H0
            Nw = N - pts[i][0]
            if K > Nw or Nw <= 0:
                continue
            if _log_hyper_cdf(k, Nw, K, n) < math.log(alpha):
                return True
        return False
    return fires


def rate_rule(N_of, tau=0.95, min_steps=5):
    bs = [0.0] + [10 ** e for e in (-4, -3.5, -3, -2.5, -2, -1.5, -1)]

    def fires(pts, j):
        if j + 1 < min_steps:
            return False
        N = N_of()
        xs, ys = pts[j][0], pts[j][1]
        if ys == 0 or xs >= N:
            return ys > 0
        # bins: papers newly screened in each paid step, with inclusions made in it
        bins, px, py = [], 0, 0
        for p in pts[: j + 1]:
            if p[0] > px:
                bins.append((px, p[0], p[1] - py))
            px, py = p[0], p[1]
        best = None
        for b in (bs if bins else []):  # profile likelihood over decay b; a has a closed form
            expo = [(math.exp(-b * x0) - math.exp(-b * x1)) / b if b else (x1 - x0) for x0, x1, _ in bins]
            tot_y, tot_e = sum(c for *_, c in bins), sum(expo)
            if tot_e <= 0 or tot_y <= 0:
                continue
            a = tot_y / tot_e
            ll = sum(c * math.log(a * e) - a * e for (_, _, c), e in zip(bins, expo) if e > 0 and c > 0) - \
                sum(a * e for (_, _, c), e in zip(bins, expo) if c == 0)
            if best is None or ll > best[0]:
                best = (ll, a, b)
        if best is None:
            return False
        _, a, b = best
        rem = a * ((math.exp(-b * xs) - math.exp(-b * N)) / b if b else (N - xs))
        return ys / (ys + rem) >= tau
    return fires


def norel_rule(h):
    def fires(pts, j):
        run = 0
        for i in range(j, 0, -1):
            if pts[i][1] > pts[i - 1][1]:
                break
            run += pts[i][0] - pts[i - 1][0]
        return run >= h and pts[j][1] > 0
    return fires


# ---------------------------------------------------------------- families: name -> [(params label, factory)]
def families():
    fam = {
        "knee (canonical)": [("rho>=156-min(rel,150), seen>=1000", lambda N: knee_rule())],
        "knee (tuned)": [(f"rho>={r}, seen>={m}", (lambda N, r=r, m=m: knee_rule(r, m)))
                         for r in (2, 3, 4, 6, 8, 12) for m in (0, 50, 100, 150, 250)],
        "hypergeom (canonical)": [("tau=.95, alpha=.05", lambda N: hypergeom_rule(N))],
        "hypergeom (tuned)": [(f"tau={t}, alpha={a}", (lambda N, t=t, a=a: hypergeom_rule(N, t, a)))
                              for t in (0.5, 0.7, 0.8, 0.9, 0.95) for a in (0.05, 0.2, 0.5)],
        "rate (tuned)": [(f"tau={t}, min steps={m}", (lambda N, t=t, m=m: rate_rule(N, t, m)))
                         for t in (0.5, 0.7, 0.8, 0.9, 0.95, 0.99) for m in (3, 5, 10)],
        "no-rel-h (tuned)": [(f"h={h}", (lambda N, h=h: norel_rule(h))) for h in (20, 40, 60, 80, 120, 160, 240)],
        "ours: floor+patience": [(f"f={OURS[0]}, k={OURS[1]}", "OURS")],
    }
    return fam


_CURVES: dict[tuple[int, bool], tuple[list, int]] = {}


def point(run, factory, oracle=False):
    if factory == "OURS":
        return rule_point(run, *OURS)
    key = (id(run), oracle)
    if key not in _CURVES:
        _CURVES[key] = curve(run, oracle)
    pts, N = _CURVES[key]
    return first_fire(pts, factory(lambda: N))


def metrics(r):
    return r["metrics"]["recall"], r["metrics"]["f1"], r["metrics"]["charged_cost"]


def mean(d, i):
    return statistics.fmean(v[i] for v in d.values())


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    out.mkdir(parents=True, exist_ok=True)
    train = {m: gather(m, TRAIN, "prompt-only") for m in MODELS}
    test_full = {m: gather(m, TEST, "prompt-only") for m in MODELS}
    test_own = {m: gather(m, TEST, "agent") for m in MODELS}
    full_train = {m: per_review(train[m], metrics) for m in MODELS}

    chosen, tune_rows = {}, []
    for oracle in (False, True):
        for fam, settings in families().items():
            if oracle and fam.startswith("ours"):
                continue
            best = None
            for label, fac in settings:
                ratios, spends = [], []
                for m in MODELS:
                    pr = per_review(train[m], lambda r, fac=fac: point(r, fac, oracle))
                    ratios.append(mean(pr, 0) / mean(full_train[m], 0))
                    spends.append(mean(pr, 2))
                row = {"family": fam, "oracle": oracle, "params": label, "retain": statistics.fmean(ratios),
                       "worst": min(ratios), "spend": statistics.fmean(spends)}
                tune_rows.append(row)
                ok = row["retain"] >= RETAIN
                key = (not ok, row["spend"] if ok else -row["retain"])
                if best is None or key < best[0]:
                    best = (key, row, fac)
            chosen[(fam, oracle)] = best

    md = ["# TAR stopping rules vs our floor+patience rule (prompt-only traces, B=40)", "",
          "x = unique papers shown to the agent, y = the agent's inclusions (oracle rows: gold relevant among "
          "papers shown). Rules tuned on train40 (cheapest setting keeping >= 97% of full-budget recall averaged "
          "over the four models; if none qualifies, the highest-retention setting), then tested on transfer + eval "
          "(32 reviews). Outcome = the agent's inclusion set where the rule fires.", "",
          "## Chosen settings (train40)", "", "| rule | labels | setting | recall kept | worst model | mean spend |",
          "|---|---|---|---|---|---|"]
    for (fam, oracle), (key, row, _) in chosen.items():
        flag = "" if not key[0] else " (none reaches 97%)"
        md.append(f"| {fam} | {'oracle' if oracle else 'agent'} | {row['params']}{flag} | {row['retain']:.3f} | "
                  f"{row['worst']:.3f} | {row['spend']:.1f} |")

    md += ["", "## Held-out test (transfer 24 + eval 8)", "",
           "| model | rule | labels | recall | F1 | spend | recall vs full budget | recall vs ours | recall vs agent's own stop |",
           "|---|---|---|---|---|---|---|---|---|"]
    res = {"chosen": {f"{f}|{'oracle' if o else 'agent'}": r["params"] for (f, o), (_, r, _) in chosen.items()},
           "test": {}}
    ours_fac = chosen[("ours: floor+patience", False)][2]
    summary = {}
    for m in MODELS:
        full = per_review(test_full[m], metrics)
        own = per_review(test_own[m], metrics)
        ours = per_review(test_full[m], lambda r: point(r, ours_fac))
        md.append(f"| {m} | full budget | — | {mean(full, 0):.3f} | {mean(full, 1):.3f} | {mean(full, 2):.1f} | — | "
                  f"{fmt_cmp(compare(ours, full, 0))} | {fmt_cmp(compare(own, full, 0))} |")
        md.append(f"| {m} | agent's own stop | — | {mean(own, 0):.3f} | {mean(own, 1):.3f} | {mean(own, 2):.1f} | "
                  f"{fmt_cmp(compare(full, own, 0))} | {fmt_cmp(compare(ours, own, 0))} | — |")
        res["test"][m] = {}
        for (fam, oracle), (_, row, fac) in chosen.items():
            pr = per_review(test_full[m], lambda r, fac=fac, o=oracle: point(r, fac, o))
            common = {rv: pr[rv] for rv in pr if rv in own}
            vs_ours = "—" if fam.startswith("ours") else fmt_cmp(compare(ours, common, 0))
            md.append(f"| {m} | {fam} | {'oracle' if oracle else 'agent'} | {mean(common, 0):.3f} | "
                      f"{mean(common, 1):.3f} | {mean(common, 2):.1f} | {fmt_cmp(compare(full, common, 0))} | "
                      f"{vs_ours} | {fmt_cmp(compare(own, common, 0))} |")
            res["test"][m][f"{fam}|{'oracle' if oracle else 'agent'}"] = [mean(common, i) for i in range(3)]
            summary.setdefault((fam, oracle), []).append((mean(common, 0) / mean(full, 0), mean(common, 2)))
    md += ["", "## Mean over the four models (held-out)", "", "| rule | labels | recall kept vs full budget | mean spend |",
           "|---|---|---|---|"]
    for (fam, oracle), vals in summary.items():
        md.append(f"| {fam} | {'oracle' if oracle else 'agent'} | {statistics.fmean(v[0] for v in vals):.3f} | "
                  f"{statistics.fmean(v[1] for v in vals):.1f} |")
    (out / "tar_stopping.md").write_text("\n".join(md) + "\n")
    (out / "tar_stopping.json").write_text(json.dumps({"tuning": tune_rows, **res}, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

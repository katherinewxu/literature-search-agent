"""Does the agent reword one query? Query similarity, agent vs the no-loop list (no API spend).

    python scripts/query_diversity.py OUT_DIR     # writes OUT_DIR/query_diversity.md

Per run, the first 8 searches of the agent and the list's 8 queries (held-out reviews, B=40):
- word overlap: mean pairwise Jaccard similarity of the queries' stemmed content words;
- result overlap (closed graph): mean pairwise Jaccard similarity of each query's BM25 top 10 over the
  review's full pool, so it measures what the query asks for, not what is left unseen;
- distinct papers (closed graph): papers in the union of those top-10 lists, per query.
An exactly repeated query returns the next unseen results (paging), which the list also does after its 8
queries. So every measure is given twice: on the first 8 searches as issued, and on the first 8 distinct
queries (case-insensitive), which counts only rewording. "exact repeats" is the share of the first 8
searches that repeat an earlier query. Runs with fewer than two searches are skipped; both sides use the same number of queries in each pair.
Paired over reviews, bootstrap CI and sign test; descriptive, outside the Holm family.
"""
import re
import statistics
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anytime_stopping import compare, fmt_cmp, load  # noqa: E402

from litsearch.environment import allowed_ids_for  # noqa: E402
from litsearch.retrieval import BM25Retriever  # noqa: E402
from litsearch.store import CorpusStore  # noqa: E402

STOP = set("a an and or of in on for to the with by from as at is are was were be after before among between via using use vs versus who that which their its".split())


def words(q):
    return frozenset(re.sub(r"(ations?|ing|ed|ies|es|s)$", "", w) for w in re.findall(r"[a-z0-9]+", q.lower()) if w not in STOP)


def jac(a, b):
    return len(a & b) / len(a | b) if a | b else 1.0


def distinct(qs):
    """Queries in order of first use, without case-insensitive exact repeats."""
    first = {}
    for q in qs:
        first.setdefault(" ".join(q.lower().split()), q)
    return list(first.values())


def searches(run):
    return [s["action"]["query"] for s in run["trace"] if s["action"]["kind"] == "search" and s["action"].get("query")]


class Pool:
    def __init__(self):
        self.stores, self.index, self.cache = {}, {}, {}

    def top(self, run, q):
        d, rv = run["matrix"]["data_dir"], run["episode"]["review_id"]
        if (d, rv) not in self.index:
            st = self.stores.setdefault(d, None) or CorpusStore.load(d)
            self.stores[d] = st
            ids = allowed_ids_for(st, st.review(rv))
            self.index[(d, rv)] = BM25Retriever([st.papers[i] for i in sorted(ids)])
        k = (d, rv, q)
        if k not in self.cache:
            self.cache[k] = frozenset(self.index[(d, rv)].search(q, 10))
        return self.cache[k]


def stats(run, qs, pool):
    w = [words(q) for q in qs]
    out = [statistics.fmean(jac(a, b) for a, b in combinations(w, 2))]
    if pool:
        t = [pool.top(run, q) for q in qs]
        out += [statistics.fmean(jac(a, b) for a, b in combinations(t, 2)), len(frozenset().union(*t)) / len(qs)]
    return out


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/scale")
    pool = Pool()
    C = {"Haiku 5.5, closed": (["ext-transfer-ablation", "synergy-v3-ablation"], "haiku-5.5", "-t07", True)}
    for tag in ("deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b"):
        C[f"{tag}, closed"] = (["scale-transfer-models", "scale-eval-models"], tag, "", True)
    C["Sonnet 5.5, closed"] = (["scale-transfer-sonnet", "scale-eval-sonnet"], "sonnet-5.5", "", True)
    md = ["# Query similarity: agent vs no-loop list (held-out reviews, first 8 searches, B=40)", "",
          "| setting | measure | reviews | agent | list | agent − list |", "|---|---|---|---|---|---|"]
    names = ["word overlap", "result overlap (BM25 top 10)", "distinct papers per query"]
    for name, (dirs, tag, t, closed) in C.items():
        ag, nl = {}, {}
        for d in dirs:
            ag.update(load(d, f"{tag}{t}", "hybrid"))
            nl.update(load(d, f"{tag}-static{t}", "keyword"))
        rep = statistics.fmean(statistics.fmean(1 - len(distinct(q)) / len(q) for q in (searches(r)[:8] for r in runs) if q)
                               for runs in ag.values() if any(searches(r) for r in runs))
        md.append(f"| {name} | exact repeats, share of searches | {len(ag)} | {rep:.3f} | 0 | |")
        for kind, pick in (("as issued", lambda q: q), ("distinct queries", distinct)):
            A, L = {}, {}
            for rv, runs in ag.items():
                pa, pl = [], []
                for r in runs:
                    q = pick(searches(r))[:8]
                    for x in nl.get(rv, []):
                        lq = distinct(searches(x))[:8]
                        n = min(len(q), len(lq))
                        if n >= 2:
                            pa.append(stats(r, q[:n], pool))
                            pl.append(stats(x, lq[:n], pool))
                if pa:
                    A[rv] = tuple(statistics.fmean(v) for v in zip(*pa))
                    L[rv] = tuple(statistics.fmean(v) for v in zip(*pl))
            for i, label in enumerate(names):
                m = lambda d: statistics.fmean(v[i] for v in d.values())
                md.append(f"| {name} | {label}, {kind} | {len(A)} | {m(A):.3f} | {m(L):.3f} | {fmt_cmp(compare(L, A, i))} |")
    (out / "query_diversity.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

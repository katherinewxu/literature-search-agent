"""Build a closed-graph benchmark from CLEF TAR 2017 (test topics: 30 Cochrane DTA reviews).

    python scripts/build_clef_tar.py RAW_DIR CACHE_DIR OUT_DIR

RAW_DIR holds the CLEF-TAR repository files (github.com/CLEF-TAR/tar, 2017-TAR/testing):
topics/<n> (title, Boolean query, PMIDs) and qrels/qrel_content_test.txt (topic 0 pmid rel;
rel=1 = included after full-text screening). Each topic becomes one review:
  universe   = the topic's Boolean-query PMIDs that OpenAlex resolves (abstract + references),
  gold       = content-level relevant PMIDs among them (the review's final included studies),
  question   = the review title; eligibility = a generic DTA criterion (CLEF topics carry none),
  graph      = OpenAlex references restricted to the universe, citers derived from them.
PMIDs are mapped with OpenAlex list requests (pmid OR-filter, 50 per request, cached). Gold labels
only go to reviews.jsonl, never to the agent. Writes works.jsonl, reviews.jsonl, splits.json
(all topics in split "clef"), manifest.json and coverage.json (pool/gold coverage per topic).
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from litsearch.models import Paper, Review  # noqa: E402
from litsearch.openalex import OpenAlexClient, paper_from_work, short_id  # noqa: E402
from litsearch.store import CorpusStore  # noqa: E402

ELIGIBILITY = ("Primary diagnostic test accuracy studies of the index test(s) in the review title, in the "
               "population and for the target condition it names, that compare the index test with a "
               "reference standard and report (or allow computing) sensitivity and specificity. Exclude "
               "reviews, editorials, case reports and animal studies.")
SELECT = "id,ids,display_name,abstract_inverted_index,publication_year,publication_date,doi,referenced_works,primary_location"
MIN_GOLD = 3


def parse_topic(text: str) -> tuple[str, str, list[str]]:
    tid = re.search(r"Topic:\s*(\S+)", text).group(1)
    title = re.search(r"Title:\s*(.+)", text).group(1).strip()
    pids = re.findall(r"^\s*(\d+)\s*$", text.split("Pids:", 1)[1], flags=re.M)
    return tid, title, pids


def main() -> None:
    raw, cache, out = (Path(a) for a in sys.argv[1:4])
    topics = {}
    for p in sorted((raw / "topics").iterdir()):
        tid, title, pids = parse_topic(p.read_text(encoding="utf-8", errors="replace"))
        topics[tid] = (title, pids)
    rel = defaultdict(set)
    for line in (raw / "qrels" / "qrel_content_test.txt").read_text().split("\n"):
        parts = line.split()
        if len(parts) == 4 and parts[3] == "1":
            rel[parts[0]].add(parts[2])

    client = OpenAlexClient(cache, delay_seconds=0.05)
    all_pmids = sorted({p for _, pids in topics.values() for p in pids})
    pmid_to_work: dict[str, dict] = {}
    for i in range(0, len(all_pmids), 50):
        chunk = all_pmids[i:i + 50]
        res = client._get("works", {"filter": "pmid:" + "|".join(chunk), "per-page": "50", "select": SELECT})
        for w in res.get("results", []):
            pm = ((w.get("ids") or {}).get("pmid") or "").rstrip("/").rsplit("/", 1)[-1]
            if pm:
                pmid_to_work[pm] = w
        if i % 5000 == 0:
            print(f"{i}/{len(all_pmids)} pmids, {len(pmid_to_work)} resolved", flush=True)

    papers: dict[str, Paper] = {}
    reviews, coverage = [], {}
    for tid, (title, pids) in sorted(topics.items()):
        works = {pm: pmid_to_work[pm] for pm in pids if pm in pmid_to_work}
        ids = {}
        for pm, w in works.items():
            if not w.get("abstract_inverted_index"):
                continue  # agents screen on title + abstract, as in CLEF Task 2
            ids[pm] = short_id(w["id"])
        pool = set(ids.values())
        gold = {ids[pm] for pm in rel[tid] if pm in ids}
        coverage[tid] = {"pmids": len(pids), "resolved": len(works), "with_abstract": len(pool),
                         "gold_pmids": len(rel[tid]), "gold_kept": len(gold)}
        if len(gold) < MIN_GOLD:
            coverage[tid]["dropped"] = f"fewer than {MIN_GOLD} gold with abstracts"
            continue
        years = []
        for pm, wid in ids.items():
            if wid not in papers:
                papers[wid] = paper_from_work(works[pm])
            if papers[wid].publication_year:
                years.append(papers[wid].publication_year)
        reviews.append(Review(id=f"CLEF17_{tid}", question=title, eligibility_criteria=ELIGIBILITY,
                              gold_ids=frozenset(gold), search_cutoff_year=max(years) if years else 2100,
                              domain="medicine (diagnostic test accuracy)", candidate_ids=frozenset(pool)))

    # citers within the corpus, from references
    citers = defaultdict(set)
    for p in papers.values():
        for r in p.references:
            if r in papers:
                citers[r].add(p.id)
    papers = {i: dataclasses.replace(p, citers=tuple(sorted(citers[i]))) for i, p in papers.items()}

    store = CorpusStore(papers.values(), reviews)
    store.save(out)
    (out / "splits.json").write_text(json.dumps({"clef": sorted(r.id for r in reviews)}, indent=2) + "\n")
    (out / "coverage.json").write_text(json.dumps(coverage, indent=1) + "\n")
    files = {f: hashlib.sha256((out / f).read_bytes()).hexdigest()
             for f in ("works.jsonl", "reviews.jsonl", "splits.json", "coverage.json")}
    (out / "manifest.json").write_text(json.dumps({
        "built_at": datetime.now(timezone.utc).isoformat(), "files": files, "paper_count": len(papers),
        "review_count": len(reviews), "schema_version": 1,
        "source": "CLEF TAR 2017 test topics (github.com/CLEF-TAR/tar) mapped to OpenAlex"}, indent=2) + "\n")
    kept = [c for c in coverage.values() if "dropped" not in c]
    print(f"{len(reviews)} reviews kept of {len(topics)}; {len(papers)} papers; "
          f"pool coverage {sum(c['with_abstract'] for c in kept) / sum(c['pmids'] for c in kept):.2f}, "
          f"gold coverage {sum(c['gold_kept'] for c in kept) / sum(c['gold_pmids'] for c in kept):.2f}")


if __name__ == "__main__":
    main()

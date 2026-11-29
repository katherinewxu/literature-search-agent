import json
import sys
import unittest
from pathlib import Path

from litsearch.data import fixture_store
from litsearch.environment import LiteratureSearchEnv
from litsearch.llm import LLMSearchAgent
from litsearch.models import EpisodeSpec
from litsearch.retrieval import BM25Retriever
from litsearch.runner import run_episode
from litsearch.stoprule import StopRuleAgent

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


class Script:
    """Searches with a fixed query every turn; includes the listed paper ids on the given turns."""

    model = "scripted"

    def __init__(self, includes):
        self.includes, self.calls = includes, 0

    def complete(self, messages, *, temperature, seed):
        self.calls += 1
        inc = self.includes.get(self.calls, [])
        return json.dumps({"include": inc, "exclude": [], "action": {"kind": "search", "query": "depression"}})


def run(budget, wrap, includes, floor=0.5, k=3):
    store = fixture_store()
    review = store.review("fixture_depression")
    spec = EpisodeSpec(review.id, review.question, review.eligibility_criteria, budget, "hybrid")
    agent = LLMSearchAgent(backend=Script(includes), name="t")
    if wrap:
        agent = StopRuleAgent(agent, floor=floor, patience=k, budget=budget)
    env = LiteratureSearchEnv(store, BM25Retriever(store.papers.values()), spec)
    return agent, run_episode(env, agent), store, review


class StopRuleTests(unittest.TestCase):
    def test_floor_delays_patience(self):
        agent, out, *_ = run(12, True, {})
        # never includes anything: patience 3 is met at spend 3, but the floor (6) holds it back
        self.assertEqual(agent.fired_at, 6)
        self.assertEqual(out["metrics"]["charged_cost"], 6)

    def test_online_matches_offline_truncation(self):
        from litsearch.stoprule import rule_point

        _, _, store, review = run(12, False, {})
        pid = sorted(review.gold_ids)[0]
        includes = {2: [pid]}
        for floor, k in ((0.0, 2), (0.5, 3), (0.25, 4)):
            _, full, *_ = run(12, False, includes)
            _, online, *_ = run(12, True, includes, floor, k)
            rec, _, spent = rule_point(full, floor, k)
            self.assertEqual(online["metrics"]["charged_cost"], spent)
            self.assertAlmostEqual(online["metrics"]["recall"], rec)


if __name__ == "__main__":
    unittest.main()

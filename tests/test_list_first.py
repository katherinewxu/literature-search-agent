import json
import unittest

from litsearch.data import fixture_store
from litsearch.environment import LiteratureSearchEnv
from litsearch.list_first import ListFirstAgent
from litsearch.models import EpisodeSpec
from litsearch.retrieval import BM25Retriever
from litsearch.runner import run_episode
from litsearch.static_query import StaticQueryAgent


class Script:
    model = "scripted"

    def __init__(self):
        self.calls = []

    def complete(self, messages, *, temperature, seed):
        self.calls.append(messages)
        system = messages[0]["content"]
        if "planning a literature search" in system:
            return json.dumps({"queries": ["depression exercise", "aerobic training mood"]})
        if "screening search results" in system:
            first = messages[1]["content"].split("PAPERS:\n- ")[1].split(" ")[0]
            return json.dumps({"include": [first]})
        return json.dumps({"include": [], "exclude": [], "action": {"kind": "stop"}})


def run(make, budget=8, mode="hybrid"):
    store = fixture_store()
    review = store.review("fixture_depression")
    spec = EpisodeSpec(review.id, review.question, review.eligibility_criteria, budget, mode)
    backend = Script()
    agent = make(backend)
    return backend, agent, run_episode(LiteratureSearchEnv(store, BM25Retriever(store.papers.values()), spec), agent)


class ListFirstTests(unittest.TestCase):
    def test_matches_list_until_handoff_then_agent_decides(self):
        _, _, base = run(lambda b: StaticQueryAgent(backend=b, n_queries=2), mode="keyword")
        backend, agent, out = run(lambda b: ListFirstAgent(b, n_queries=2, rounds=1, agent_suffix=" SUFFIX"))
        n = len(out["trace"]) - 1  # the last event is the agent's stop
        key = lambda e: (e["action"], e["result_ids"], e["included_ids"], e["budget_after"])
        self.assertEqual([key(e) for e in out["trace"][:n]], [key(e) for e in base["trace"][:n]])
        self.assertEqual(sum(e["action"]["kind"] == "search" for e in out["trace"]), 2)
        self.assertEqual(out["trace"][-1]["action"]["kind"], "stop")
        self.assertEqual(agent.handoff_budget, out["trace"][-1]["budget_after"])
        self.assertEqual(out["agent_errors"], [])

    def test_agent_sees_list_queries_and_suffix_is_agent_only(self):
        backend, _, _ = run(lambda b: ListFirstAgent(b, n_queries=2, rounds=1, agent_suffix=" SUFFIX"))
        *listed, last = backend.calls
        self.assertTrue(last[0]["content"].endswith(" SUFFIX"))
        self.assertFalse(any("SUFFIX" in m[0]["content"] for m in listed))
        self.assertIn('search "depression exercise" (1 pages)', last[1]["content"])
        self.assertIn("UNSCREENED PAPERS (0)", last[1]["content"])


if __name__ == "__main__":
    unittest.main()

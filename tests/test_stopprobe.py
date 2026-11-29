import json
import unittest

from litsearch.data import fixture_store
from litsearch.environment import LiteratureSearchEnv
from litsearch.llm import LLMSearchAgent
from litsearch.models import EpisodeSpec
from litsearch.retrieval import BM25Retriever
from litsearch.runner import run_episode
from litsearch.stopprobe import StopProbeAgent


class Script:
    model = "scripted"

    def __init__(self, kinds):
        self.kinds, self.calls, self.n = list(kinds), [], 0

    def complete(self, messages, *, temperature, seed):
        self.calls.append(messages)
        if "estimated_recall_percent" in messages[-1]["content"]:
            return 'Sure: {"estimated_recall_percent": 85, "reason": "results dried up"}'
        kind = self.kinds[min(self.n, len(self.kinds) - 1)]
        self.n += 1
        action = {"kind": kind, "query": "depression relapse"} if kind == "search" else {"kind": kind}
        return json.dumps({"include": [], "exclude": [], "action": action})


def run(kinds, budget=5):
    store = fixture_store()
    review = store.review("fixture_depression")
    spec = EpisodeSpec(review.id, review.question, review.eligibility_criteria, budget, "hybrid")
    backend = Script(kinds)
    agent = StopProbeAgent(LLMSearchAgent(backend=backend, name="t"), name="t")
    out = run_episode(LiteratureSearchEnv(store, BM25Retriever(store.papers.values()), spec), agent)
    return backend, out


class StopProbeTests(unittest.TestCase):
    def test_probe_recorded_and_episode_unchanged(self):
        backend, out = run(["search", "stop"])
        probe = out["agent_summary"]["stop_probe"]
        self.assertEqual(probe["estimated_recall_percent"], 85.0)
        self.assertEqual(probe["reason"], "results dried up")
        self.assertEqual(probe["budget_left"], 3)  # 1 seed + 1 search of 5
        self.assertEqual(len(backend.calls), 3)  # 2 turns + 1 probe
        self.assertEqual(sum(ev["action"]["kind"] == "search" for ev in out["trace"]), 1)
        # the probe replays the stopping turn's prompt and reply
        self.assertEqual(backend.calls[2][:2], backend.calls[1][:2])

    def test_probe_runs_once(self):
        backend, out = run(["stop"], budget=2)
        self.assertEqual(len(backend.calls), 2)


if __name__ == "__main__":
    unittest.main()

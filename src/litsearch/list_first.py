"""List first, then agent: the fixed query list opens the search and the LLM agent takes over.

Phase 1 is ``StaticQueryAgent`` for ``rounds * n_queries`` searches. Its prompts are the ones of the
no-loop baseline, so with the same model, temperature and seed the two episodes are identical up to
the handoff. Phase 2 is the unchanged ``LLMSearchAgent``: it starts from everything the list showed
and included, sees the list's queries in its action history, and may search, expand citations, read or
stop. ``agent_suffix`` (e.g. the "use your full budget" rule) is added to the agent's system prompt only.
"""
from __future__ import annotations

import dataclasses
from typing import Any

from .llm import LLMSearchAgent, _clip
from .models import Action, ActionKind, Observation
from .static_query import StaticQueryAgent


class SuffixBackend:
    """Adds a suffix to the system message before calling the shared backend."""

    def __init__(self, backend, suffix: str) -> None:
        self.backend, self.suffix, self.model = backend, suffix, backend.model

    def complete(self, messages, *, temperature, seed):
        head = {**messages[0], "content": messages[0]["content"] + self.suffix}
        return self.backend.complete([head, *messages[1:]], temperature=temperature, seed=seed)


class ListFirstAgent:
    def __init__(self, backend, *, name: str = "list-first", n_queries: int = 8, rounds: int = 2,
                 temperature: float = 0.0, seed: int | None = None, agent_suffix: str = "") -> None:
        self.name = name
        self.list = StaticQueryAgent(backend=backend, n_queries=n_queries, temperature=temperature, seed=seed)
        # The list's queries take n_queries history lines; the agent keeps its usual 12 lines on top.
        self.agent = LLMSearchAgent(backend=SuffixBackend(backend, agent_suffix), name=name, temperature=temperature,
                                    seed=seed, history_shown=12 + n_queries)
        self.list_searches = rounds * n_queries
        self.handoff_budget: int | None = None
        self._issued: list[str] = []
        self._results: dict[str, int] = {}
        self._shown: dict[str, dict[str, Any]] = {}
        self._seen_batches: set[int] = set()

    @property
    def turns(self):
        return self.list.turns + self.agent.turns

    def _track(self, observation: Observation) -> None:
        result = observation.last_result
        if result.get("type") not in {"seeds", "search"} or observation.action_count in self._seen_batches:
            return
        self._seen_batches.add(observation.action_count)
        papers = list(result.get("papers") or [])
        for paper in papers:
            self._shown.setdefault(paper["id"], paper)
        if result["type"] == "search" and self._issued:
            query = self._issued[-1]
            self._results[query] = self._results.get(query, 0) + len(papers)

    def _hand_off(self, observation: Observation) -> None:
        self.handoff_budget = observation.remaining_budget
        for paper_id, paper in self._shown.items():
            self.agent._titles[paper_id] = paper.get("title") or ""
            self.agent._years[paper_id] = paper.get("publication_year")
            self.agent._decided.add(paper_id)
        for query in dict.fromkeys(self._issued):
            pages = self._issued.count(query)
            self.agent._history.append(f'search "{_clip(query, 120)}" ({pages} pages) -> {self._results.get(query, 0)} results')

    def act(self, observation: Observation) -> Action:
        if self.handoff_budget is None:
            self._track(observation)
            action = self.list.act(observation)
            if action.kind != ActionKind.SEARCH:
                return action
            if len(self._issued) < self.list_searches:
                self._issued.append(action.query)
                return action
            self._hand_off(observation)
            # The last batch was screened by the list, so the agent has no new result to absorb.
            observation = dataclasses.replace(observation, last_result={"type": "handoff"})
        return self.agent.act(observation)

    def summary(self) -> dict[str, Any]:
        return {"backend_model": self.agent.backend.model, "temperature": self.agent.temperature, "seed": self.agent.seed,
                "handoff_budget": self.handoff_budget, "list": self.list.summary(), "agent": self.agent.summary()}

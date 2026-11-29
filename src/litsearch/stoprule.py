"""Environment-enforced stopping rule: floor f + patience k.

The episode is ended for the agent at the first paid step where (a) at least ``floor * budget``
has been spent and (b) the last ``patience`` paid steps, each counted together with the free
screening decisions that follow it, added no inclusion. The rule only uses what the agent can see
(spend and its own inclusions), never gold labels. The wrapped agent's own STOP is honoured.

Concretely, when the wrapped agent proposes an action that may cost budget, the wrapper first
closes the current paid step and checks the rule; if it fires, the proposal is replaced by STOP.
Because the rule depends only on the past, enforcing it online gives the same episode as
truncating an unconstrained trajectory where the rule first fires (``scripts/stopping_rule.py``).
"""
from __future__ import annotations

from typing import Any

from .models import Action, ActionKind, Observation

FREE = {ActionKind.INCLUDE, ActionKind.EXCLUDE, ActionKind.STOP}


class StopRuleAgent:
    def __init__(self, inner, floor: float = 0.5, patience: int = 3, budget: int | None = None,
                 name: str | None = None) -> None:
        self.inner = inner
        self.floor = float(floor)
        self.patience = int(patience)
        self.budget = budget
        self.name = name or f"{inner.name}-rule"
        self._last_budget: int | None = None
        self._seg_start_inc = 0  # inclusions when the current paid step began
        self._prev_inc = 0  # inclusions at the previous observation
        self._dry = 0  # consecutive closed paid steps that added no inclusion
        self.fired_at: int | None = None  # budget spent when the rule fired

    def __getattr__(self, item: str) -> Any:
        return getattr(self.inner, item)

    def act(self, observation: Observation) -> Action:
        inc = len(observation.included_ids)
        if self._last_budget is None:
            # First decision: the seed retrieval (paid step zero) has just happened.
            self._seg_start_inc = 0
        elif observation.remaining_budget < self._last_budget:
            # A paid step happened since the previous observation: close the segment before it.
            self._dry = self._dry + 1 if self._prev_inc <= self._seg_start_inc else 0
            self._seg_start_inc = self._prev_inc
        self._last_budget = observation.remaining_budget
        self._prev_inc = inc

        action = self.inner.act(observation)
        if action.kind in FREE or self.budget is None:
            return action
        dry = self._dry + 1 if inc <= self._seg_start_inc else 0
        spent = self.budget - observation.remaining_budget
        if dry >= self.patience and spent >= self.floor * self.budget:
            self.fired_at = spent
            return Action(ActionKind.STOP)
        return action

    def summary(self) -> dict[str, Any]:
        base = self.inner.summary() if hasattr(self.inner, "summary") else {}
        return {**base, "stop_rule": {"floor": self.floor, "patience": self.patience, "fired_at_spend": self.fired_at}}


def rule_point(run: dict[str, Any], floor: float, k: int) -> tuple[float, float, int]:
    """Offline version: (recall, F1, spend) where floor-f + patience-k first fires on a logged run,
    else the run's final metrics. Paid steps are segmented with the free steps that follow them."""
    budget = run["episode"]["budget"]
    segs: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    for s in run["trace"]:
        if s["charged_cost"] > 0 or cur is None:
            if cur is not None:
                segs.append(cur)
            cur = {"start_inc": segs[-1]["end_inc"] if segs else 0, "end": s}
        else:
            cur["end"] = s
        cur["end_inc"] = len(s["included_ids"])
    if cur is not None:
        segs.append(cur)
    dry = 0
    for g in segs:
        dry = dry + 1 if g["end_inc"] <= g["start_inc"] else 0
        e = g["end"]
        spent = budget - e["budget_after"]
        if dry >= k and spent >= floor * budget:
            p, r = e["precision_after"], e["recall_after"]
            return r, (2 * p * r / (p + r) if p + r else 0.0), spent
    m = run["metrics"]
    return m["recall"], m["f1"], m["charged_cost"]

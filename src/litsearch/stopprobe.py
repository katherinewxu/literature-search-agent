"""Measurement wrapper: when the agent stops, ask how much of the relevant literature it thinks it found.

The episode is unchanged: the wrapped agent's actions pass through untouched, and the STOP is
always honoured. On the first STOP, one extra model call replays the stopping turn's prompt and
reply, then asks for a recall estimate and a reason. The answer is stored in ``summary()`` under
``stop_probe`` (budget left, estimated recall, reason), so it lands in the run's ``agent_summary``.
Gold labels are never shown; the evaluator compares the estimate with true recall afterwards.

At T=0 the wrapped agent's turns hit the response cache, so a probe rerun of an existing episode
costs only the probe call.
"""
from __future__ import annotations

import json
import re
from typing import Any

from .models import Action, ActionKind, Observation

PROBE = (
    "You chose to stop. Before the episode ends, estimate: of ALL studies in this collection that "
    "meet the eligibility criteria (including ones you never saw), what percentage have you "
    "included so far? Also say briefly why you stopped now. Reply with one JSON object: "
    '{"estimated_recall_percent": <0-100>, "reason": "<one sentence>"}'
)


def _parse(text: str) -> tuple[float | None, str]:
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", text):
        try:
            value, _ = decoder.raw_decode(text, match.start())
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict) and "estimated_recall_percent" in value:
            try:
                est = float(value["estimated_recall_percent"])
            except (TypeError, ValueError):
                est = None
            return est, str(value.get("reason") or "")[:500]
    return None, text[:500]


class StopProbeAgent:
    def __init__(self, inner, name: str | None = None) -> None:
        self.inner = inner
        self.name = name or f"{inner.name}-probe"
        self.probe: dict[str, Any] | None = None

    def __getattr__(self, item: str) -> Any:  # turns, record_turns, ... come from the inner agent
        return getattr(self.inner, item)

    def act(self, observation: Observation) -> Action:
        queued = bool(self.inner._queue)
        action = self.inner.act(observation)
        if action.kind == ActionKind.STOP and self.probe is None and self.inner.turns:
            turn = self.inner.turns[-1]
            messages = [*turn.messages, {"role": "assistant", "content": turn.response},
                        {"role": "user", "content": PROBE}]
            try:
                reply = self.inner.backend.complete(messages, temperature=0.0, seed=None)
                est, reason = _parse(reply)
            except Exception as exc:  # a failed probe must not change the episode
                est, reason = None, f"probe failed: {type(exc).__name__}: {exc}"[:500]
            self.probe = {"budget_left": observation.remaining_budget, "included": len(observation.included_ids),
                          "estimated_recall_percent": est, "reason": reason, "from_queue": queued}
        return action

    def summary(self) -> dict[str, Any]:
        base = self.inner.summary() if hasattr(self.inner, "summary") else {}
        return {**base, "stop_probe": self.probe}

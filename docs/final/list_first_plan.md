# List first, then agent: plan (written 2026-12-08, before any run)

**Question.** The fixed list finds more eligible studies; the agent is more precise. Does opening with the list and then
handing over to the agent beat both, at the same budget?

**System** (`src/litsearch/list_first.py`). The no-loop list runs for 16 searches (its 8 queries, two pages each). The
unchanged agent, with the "use your full budget" prompt, then spends the rest of the 40 calls. It starts from the list's
inclusions and sees the list's queries in its history. With the same model, temperature and seed, the episode equals the
no-loop run up to the handoff. The handoff point was fixed by design and not tuned.

**Data.** Closed graph, 32 held-out reviews (24 transfer, 8 evaluation), B=40. Haiku 5.5 at T=0.7, three repeats; DeepSeek
V4.1 Flash, GPT-6 Luna and Qwen3-32B at T=0, one run. These match the runs they are compared with.

**Main comparisons**, per model, paired over reviews, recall and F1, bootstrap CI and sign test:
list-first minus no-loop list; list-first minus the full-budget-prompt agent.

**Secondary arm.** The same system with "when in doubt, include" added to the agent phase.

**Reporting.** All four models and both arms are reported whatever the result. The analysis is outside the 61-test Holm
family and is exploratory: these 32 reviews have already been used to study the other arms.

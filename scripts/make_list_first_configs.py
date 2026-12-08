"""Configs for the list-first system (docs/final/list_first_plan.md): configs/scale/list_first{,_lenient}_{split}_{group}.json."""
import copy
import json
from pathlib import Path

from make_workshop_configs import LENIENT, S, SRC, write

SPEND_CAP = 170.0
for key, src in SRC.items():
    base = json.loads(Path(src).read_text())
    split, t = key.split("_")[0], "-t07" if key.endswith("haiku") else ""
    by = {a["label"]: a for a in base["agents"]}
    for arm, extra in (("", ""), ("-lenient", LENIENT)):
        agents = []
        for label, static in by.items():
            if not label.endswith(f"-static{t}"):
                continue
            tag = label.removesuffix(f"-static{t}")
            own = static.get("system_suffix", "")  # e.g. Qwen's /no_think, kept on the shared backend
            prompt = by[f"{tag}-prompt{t}"]["system_suffix"]
            assert prompt.startswith(own) and "BUDGET RULE" in prompt and static["n_queries"] == 8
            a = copy.deepcopy(static)
            a.pop("screen")
            a.update(name="list_first", rounds=2, modes=["hybrid"], label=f"{tag}-listfirst{arm}{t}",
                     agent_suffix=prompt[len(own):] + extra, spend_cap_usd=SPEND_CAP)
            agents.append(a)
        assert agents
        write(f"list_first{arm.replace('-', '_')}_{key}", {**base, "agents": agents, "output_dir": f"{S}/runs/scale-{split}-listfirst"})

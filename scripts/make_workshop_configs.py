"""Configs for the workshop-paper follow-ups (run once; outputs under configs/scale/).

  rule_online_*  : the prompt-only arm with the floor+patience stopping rule enforced online by the
                   environment (src/litsearch/stoprule.py), held-out reviews. Same seeds and prompts as
                   the logged prompt-only runs, so model calls replay from the response cache.
  prompt2_*      : a second, independently worded budget instruction (no search-strategy hints),
                   held-out reviews, T=0, one run per review.
"""
import copy
import json
from pathlib import Path

S = "/scratch/users/kwx04/literature-search-agent"
PROMPT2 = ("\n\nNOTE ON BUDGET: unused budget is wasted, and there is no credit for finishing early. "
           "Keep choosing search or citation actions until your remaining budget is 0; choose stop only "
           "once no budget is left.")
RULE = {"floor": 0.5, "patience": 3}
SRC = {"transfer_models": "configs/scale/transfer_models.json", "eval_models": "configs/scale/eval_models.json",
       "transfer_haiku": "configs/llm/transfer_ablation.json", "eval_haiku": "configs/llm/v3_ablation.json"}


def write(name, cfg):
    p = Path("configs/scale") / f"{name}.json"
    p.write_text(json.dumps(cfg, indent=2) + "\n")
    print(p, len(cfg["agents"]), "agents ->", cfg["output_dir"])


for key, src in SRC.items():
    base = json.loads(Path(src).read_text())
    split = key.split("_")[0]
    # online rule: prompt-only arms (Haiku: the T=0.7 x3 arm the offline rule was evaluated on)
    want = "-prompt-t07" if key.endswith("haiku") else "-prompt"
    agents = []
    for a in base["agents"]:
        if a["label"].endswith(want):
            b = copy.deepcopy(a)
            b["stop_rule"] = RULE
            b["label"] = a["label"].replace("-prompt", "-prompt-rule")
            b["spend_cap_usd"] = 85.0
            agents.append(b)
    write(f"rule_online_{key}", {**base, "agents": agents, "output_dir": f"{S}/runs/scale-{split}-rule"})
    # second wording: from each prompt-only arm at T=0
    agents = []
    for a in base["agents"]:
        if a["label"].endswith("-prompt"):
            b = copy.deepcopy(a)
            b["system_suffix"] = (a["system_suffix"].split("\n\nBUDGET RULE:")[0]) + PROMPT2
            b["label"] = a["label"] + "2"
            b["spend_cap_usd"] = 85.0
            agents.append(b)
    write(f"prompt2_{key}", {**base, "agents": agents, "output_dir": f"{S}/runs/scale-{split}-prompt2"})

# CLEF TAR 2017 (external benchmark): the four arms for every model at T=0, one run per review.
models = json.loads(Path(SRC["transfer_models"]).read_text())
haiku = json.loads(Path(SRC["transfer_haiku"]).read_text())
clef = {**models, "data_dir": f"{S}/data/clef-tar-2017", "split": "clef", "output_dir": f"{S}/runs/clef-models"}
clef.pop("reviews", None)
agents = [copy.deepcopy(a) for a in models["agents"]]
for a in haiku["agents"]:
    if a["label"].endswith("-t07"):
        b = copy.deepcopy(a)
        b.update(temperature=0.0, repeats=1, label=a["label"].removesuffix("-t07"))
        agents.append(b)
for a in agents:
    a["spend_cap_usd"] = 85.0
write("clef_models", {**clef, "agents": agents})

# Lenient inclusion: the prompt-only arm plus an "include when in doubt" rule, held-out reviews, T=0.
# Tests whether the remaining recall gap to the no-loop list is the agent's inclusion threshold.
LENIENT = ("\n\nINCLUSION RULE: when in doubt, include. A missed eligible study costs much more than an "
           "ineligible one, which human screeners remove later. Include every paper whose title could "
           "plausibly meet the criteria; exclude only papers that clearly do not.")
for key, src in SRC.items():
    base = json.loads(Path(src).read_text())
    split = key.split("_")[0]
    agents = []
    for a in base["agents"]:
        if a["label"].endswith("-prompt"):
            b = copy.deepcopy(a)
            b["system_suffix"] = a["system_suffix"] + LENIENT
            b["label"] = a["label"] + "-lenient"
            b["spend_cap_usd"] = 85.0
            agents.append(b)
    write(f"lenient_{key}", {**base, "agents": agents, "output_dir": f"{S}/runs/scale-{split}-lenient"})

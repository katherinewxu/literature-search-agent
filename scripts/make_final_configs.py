"""Configs for the final runs funded by the remaining class credits (outputs under configs/scale/).

  sonnet_{split}      : Sonnet 5.5 with all five arms (agent, no-stop, prompt-only, no-loop, lenient) on the
                        held-out reviews, T=0, built from the DeepSeek arms of the scale configs.
  t07_{split}         : DeepSeek, GPT-6 Luna, Qwen3-32B, four arms at T=0.7 x2 (run-to-run variance).
  clef_lenient        : the prompt-only + "include when in doubt" arm on CLEF TAR for all four models
                        (the stopping rule is applied offline; online enforcement equals truncation).
  clef_sonnet, sonnet_train40 : Sonnet 5.5, the same five arms on CLEF TAR and on the 40 training-split reviews.
Every config caps the shared spend ledger at SPEND_CAP.
"""
import copy
import json
from pathlib import Path

from make_workshop_configs import LENIENT, S

SPEND_CAP = 165.0
SONNET = {"model": "anthropic/claude-sonnet-5.5", "price_per_mtok": [2.0, 10.0]}


def write(name, cfg):
    for a in cfg["agents"]:
        a["spend_cap_usd"] = SPEND_CAP
    p = Path("configs/scale") / f"{name}.json"
    p.write_text(json.dumps(cfg, indent=2) + "\n")
    print(p, len(cfg["agents"]), "agents ->", cfg["output_dir"])


def lenient(a):
    b = copy.deepcopy(a)
    b["system_suffix"] = a["system_suffix"] + LENIENT
    b["label"] = a["label"] + "-lenient"
    return b


def sonnet_arms(base):
    ds = [a for a in base["agents"] if a["label"].startswith("deepseek-v4.1-flash")]
    agents = []
    for a in ds:
        b = copy.deepcopy(a)
        b.update(SONNET)
        b.pop("extra_body", None)
        b["label"] = a["label"].replace("deepseek-v4.1-flash", "sonnet-5.5")
        agents.append(b)
    agents.append(lenient(next(a for a in agents if a["label"] == "sonnet-5.5-prompt")))
    return agents


for split in ("transfer", "eval"):
    base = json.loads(Path(f"configs/scale/{split}_models.json").read_text())
    agents = sonnet_arms(base)
    write(f"sonnet_{split}", {**base, "agents": agents, "output_dir": f"{S}/runs/scale-{split}-sonnet"})

    agents = []
    for a in base["agents"]:
        b = copy.deepcopy(a)
        b.update(temperature=0.7, repeats=2)
        b["label"] = a["label"] + "-t07"
        agents.append(b)
    write(f"t07_{split}", {**base, "agents": agents, "output_dir": f"{S}/runs/scale-{split}-t07"})

clef = json.loads(Path("configs/scale/clef_models.json").read_text())
agents = [lenient(a) for a in clef["agents"] if a["label"].endswith("-prompt")]
write("clef_lenient", {**clef, "agents": agents, "output_dir": f"{S}/runs/clef-lenient"})
write("clef_sonnet", {**clef, "agents": sonnet_arms(clef), "output_dir": f"{S}/runs/clef-sonnet"})
train = json.loads(Path("configs/scale/train40_models.json").read_text())
write("sonnet_train40", {**train, "agents": sonnet_arms(train), "output_dir": f"{S}/runs/scale-train40-sonnet"})

"""Generate the paper-scale stopping-ablation configs (cap $85, user-approved 2026-11-29).

    python scripts/make_scale_configs.py   # writes configs/scale/*.json

Two experiments, both closed graph, B=40, hybrid mode (no-loop arm in keyword mode):
  1. Haiku 5.5 on the 40 train-split reviews (never used to train Haiku), 4 arms, T=0.7 x3,
     so the Haiku stopping result can be pooled over all 72 reviews.
  2. Three more model families (DeepSeek V4.1 Flash, GPT-6 Luna, Qwen3-32B) on all 72 reviews,
     4 arms, T=0 x1, to test whether early stopping generalizes beyond Claude.
  4. Live-web replication (original web environment, live OpenAlex) for DeepSeek and GPT-6 Luna on
     the transfer and eval splits, 4 arms, T=0 x1 (Qwen3-32B skipped: weakest, most malformed replies).
  3. Stop probe: the T=0 agent arm of all four models with StopProbeAgent, which asks at STOP what
     fraction of the eligible studies the agent believes it has found (agent turns hit the cache).
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
S = "/scratch/users/kwx04/literature-search-agent"
CAP = 85.0
PROMPT = ("\n\nBUDGET RULE: you must use your full budget. Do not choose stop while any budget remains; "
          "if results dry up, try new queries (synonyms, populations, interventions, outcomes, study designs) "
          "or expand the citations of included papers.")
EVAL8 = ["Appenzeller-Herzog_2019", "Bos_2018", "Brouwer_2019", "Donners_2021", "Hall_2011",
         "Leenaars_2019", "Meijboom_2021", "Muthu_2020"]
SPLITS = {  # name -> dataset selector
    "train40": {"data_dir": f"{S}/data/synergy-ext-train-v2", "split": "train"},
    "transfer": {"data_dir": f"{S}/data/synergy-ext-transfer-v2", "split": "transfer"},
    "eval": {"data_dir": f"{S}/data/synergy-v3", "reviews": EVAL8},
}
MODELS = {  # tag -> (model id, price per Mtok in/out, extra request fields, system suffix, max_tokens)
    "haiku-5.5": ("anthropic/claude-haiku-5.5", [0.1, 0.5], {"reasoning": {"enabled": False}}, "", 1500),
    "deepseek-v4.1-flash": ("deepseek/deepseek-v4.1-flash", [0.051, 0.567], {"reasoning": {"enabled": False}}, "", 1500),
    "gpt-6-luna": ("openai/gpt-6-luna", [0.1, 0.5], {"reasoning": {"effort": "low"}}, "", 4000),
    "qwen3-32b": ("qwen/qwen3-32b", [0.08, 0.28], {}, "\n/no_think", 1500),
}


def arms(tag, temperature, repeats):
    model, price, extra, suffix, max_tokens = MODELS[tag]
    t = "-t07" if temperature else ""
    base = {"model": model, "price_per_mtok": price, "temperature": temperature,
            "base_url": "https://openrouter.ai/api/v1", "cache_dir": f"{S}/cache/llm",
            "spend_ledger": f"{S}/spend/openrouter.jsonl", "spend_cap_usd": CAP,
            "max_tokens": max_tokens, "budgets": [40], "repeats": repeats}
    if extra:
        base["extra_body"] = extra
    if suffix:
        base["system_suffix"] = suffix
    llm = {**base, "name": "llm", "modes": ["hybrid"]}
    return [
        {**llm, "label": f"{tag}{t}"},
        {**llm, "label": f"{tag}-nostop{t}", "no_stop": True, "max_refusals": 2},
        {**llm, "label": f"{tag}-prompt{t}", "system_suffix": suffix + PROMPT},
        {**base, "name": "static_query", "label": f"{tag}-static{t}", "screen": True, "n_queries": 8,
         "modes": ["keyword"]},
    ]


def config(split, agents, out, note):
    return {**SPLITS[split], "index_scope": "pool", "seed": 329, "budgets": [40],
            "output_dir": f"{S}/runs/{out}", "agents": agents, "_note": note}


def main():
    dst = REPO / "configs/scale"
    dst.mkdir(exist_ok=True)
    others = ["deepseek-v4.1-flash", "gpt-6-luna", "qwen3-32b"]
    cfgs = {
        "train40_haiku_ablation": config("train40", arms("haiku-5.5", 0.7, 3), "scale-train40-haiku",
                                         "Haiku stopping ablation on the 40 train-split reviews, T=0.7 x3."),
        "smoke_models": {**config("eval", [a for m in others for a in arms(m, 0.0, 1)], "scale-smoke",
                                  "1-review B=10 smoke test of the new model families."),
                         "reviews": EVAL8[:1], "budgets": [10]},
    }
    for split in SPLITS:
        cfgs[f"{split}_models"] = config(split, [a for m in others for a in arms(m, 0.0, 1)],
                                         f"scale-{split}-models",
                                         f"Stopping ablation for 3 more model families on {split}, T=0 x1.")
    for split in SPLITS:  # stop probe: T=0 agent arm replayed from cache + one probe call per episode
        probe = [{**arms(m, 0.0, 1)[0], "label": f"{m}-probe", "stop_probe": True} for m in ["haiku-5.5", *others]]
        cfgs[f"{split}_probe"] = config(split, probe, f"scale-{split}-probe",
                                        f"Stop probe (self-estimated recall at STOP) on {split}, T=0.")
    # Live web, same arms as the Haiku web ablation. One config per model and split, so the daily
    # OpenAlex request budget (~25 episodes/day) finishes one model before starting the next
    # (farmshare/web_daily.sbatch runs them in order and resubmits itself after each UTC reset).
    for m in ["deepseek-v4.1-flash", "gpt-6-luna"]:
        for split in ("transfer", "eval"):
            cfgs[f"web_{split}_{m}"] = {**config(split, arms(m, 0.0, 1), f"scale-web-{split}-models",
                                                 f"Live-web stopping ablation, {m}, {split}, T=0."),
                                        "universe": "openalex",
                                        "openalex_cache": f"{S}/cache/openalex-web"}
    for a in cfgs["smoke_models"]["agents"]:
        a["budgets"] = [10]
    for name, c in cfgs.items():
        (dst / f"{name}.json").write_text(json.dumps(c, indent=2) + "\n")
        print(name, len(c["agents"]), "arms")


if __name__ == "__main__":
    main()

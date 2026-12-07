# Live-web stopping ablation, DeepSeek V4.1 Flash and GPT-6 Luna

Live OpenAlex, original web environment, B=40, T=0, transfer 24 + eval 8.

## deepseek-v4.1-flash

| arm | reviews | recall | F1 | spend |
|---|---|---|---|---|
| agent | 32 | 0.164 | 0.153 | 34.0 |
| no-stop | 32 | 0.184 | 0.162 | 40.0 |
| prompt-only | 32 | 0.170 | 0.150 | 39.5 |
| no-loop | 32 | 0.228 | 0.146 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.020 [+0.007, +0.034] 15/4 p=0.0192 (n=32) | +0.009 [-0.000, +0.018] 19/11 p=0.2 (n=32) |
| prompt − agent | +0.006 [-0.016, +0.029] 15/8 p=0.21 (n=32) | -0.003 [-0.024, +0.019] 14/17 p=0.72 (n=32) |
| prompt − no-loop | -0.057 [-0.095, -0.023] 9/18 p=0.122 (n=32) | +0.005 [-0.019, +0.030] 18/14 p=0.597 (n=32) |
| no-loop − agent | +0.063 [+0.022, +0.108] 20/10 p=0.0987 (n=32) | -0.007 [-0.037, +0.021] 15/17 p=0.86 (n=32) |

## gpt-6-luna

Incomplete (agent 4/32, no-stop 4/32, prompt-only 3/32, no-loop 2/32): not analysed.


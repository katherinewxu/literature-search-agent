# List first, then agent (closed graph, 32 held-out reviews, B=40)

Plan: `docs/final/list_first_plan.md`. Outside the 61-test Holm family; exploratory.

## haiku-5.5

| arm | reviews | recall | precision | F1 | included | spend | found | rejected | never shown | USD per episode |
|---|---|---|---|---|---|---|---|---|---|---|
| agent | 32 | 0.473 | 0.354 | 0.354 | 76.8 | 28.1 | 0.473 | 0.132 | 0.395 | 0.0080 |
| prompt-only | 32 | 0.556 | 0.305 | 0.357 | 108.6 | 39.4 | 0.556 | 0.149 | 0.295 | 0.0121 |
| no-loop | 32 | 0.604 | 0.234 | 0.303 | 158.7 | 40.0 | 0.604 | 0.073 | 0.323 | 0.0045 |
| list-first | 32 | 0.603 | 0.270 | 0.337 | 134.3 | 39.2 | 0.603 | 0.095 | 0.302 |  |
| list-first lenient | 32 | 0.646 | 0.227 | 0.301 | 174.1 | 39.2 | 0.646 | 0.064 | 0.290 |  |

| comparison | recall | F1 |
|---|---|---|
| list-first − no-loop | -0.001 [-0.017, +0.015] 12/16 p=0.572 (n=32) | +0.034 [+0.025, +0.043] 29/3 p=2.56e-06 (n=32) |
| list-first − prompt-only | +0.047 [+0.029, +0.066] 28/2 p=8.68e-07 (n=32) | -0.020 [-0.034, -0.007] 11/21 p=0.11 (n=32) |
| list-first − agent | +0.129 [+0.097, +0.167] 31/0 p=9.31e-10 (n=32) | -0.017 [-0.049, +0.015] 12/20 p=0.215 (n=32) |
| list-first lenient − no-loop | +0.042 [+0.023, +0.065] 24/5 p=0.000546 (n=32) | -0.002 [-0.012, +0.008] 12/20 p=0.215 (n=32) |
| list-first lenient − list-first | +0.043 [+0.027, +0.064] 25/2 p=5.65e-06 (n=32) | -0.036 [-0.048, -0.024] 5/27 p=0.000113 (n=32) |

Same as the no-loop run up to the handoff: 192/192 episodes. Episodes with a model error: 0/192.

## deepseek-v4.1-flash

| arm | reviews | recall | precision | F1 | included | spend | found | rejected | never shown | USD per episode |
|---|---|---|---|---|---|---|---|---|---|---|
| agent | 32 | 0.469 | 0.423 | 0.392 | 75.1 | 35.9 | 0.469 | 0.188 | 0.343 | 0.0080 |
| prompt-only | 32 | 0.502 | 0.402 | 0.402 | 83.3 | 39.6 | 0.502 | 0.178 | 0.320 | 0.0088 |
| no-loop | 32 | 0.549 | 0.317 | 0.360 | 114.8 | 40.0 | 0.549 | 0.111 | 0.340 | 0.0035 |
| list-first | 32 | 0.535 | 0.338 | 0.374 | 100.6 | 39.6 | 0.535 | 0.135 | 0.330 |  |
| list-first lenient | 32 | 0.586 | 0.273 | 0.337 | 134.0 | 39.8 | 0.586 | 0.089 | 0.325 |  |

| comparison | recall | F1 |
|---|---|---|
| list-first − no-loop | -0.014 [-0.031, +0.004] 4/18 p=0.00434 (n=32) | +0.014 [-0.000, +0.028] 24/8 p=0.007 (n=32) |
| list-first − prompt-only | +0.033 [+0.005, +0.062] 17/10 p=0.248 (n=32) | -0.028 [-0.052, -0.005] 8/24 p=0.007 (n=32) |
| list-first − agent | +0.067 [+0.032, +0.108] 19/6 p=0.0146 (n=32) | -0.018 [-0.055, +0.016] 13/19 p=0.377 (n=32) |
| list-first lenient − no-loop | +0.037 [+0.016, +0.062] 17/7 p=0.0639 (n=32) | -0.023 [-0.040, -0.008] 7/25 p=0.0021 (n=32) |
| list-first lenient − list-first | +0.050 [+0.028, +0.074] 24/2 p=1.05e-05 (n=32) | -0.037 [-0.055, -0.020] 6/26 p=0.000535 (n=32) |

Same as the no-loop run up to the handoff: 64/64 episodes. Episodes with a model error: 4/64.

## gpt-6-luna

| arm | reviews | recall | precision | F1 | included | spend | found | rejected | never shown | USD per episode |
|---|---|---|---|---|---|---|---|---|---|---|
| agent | 32 | 0.453 | 0.440 | 0.403 | 57.1 | 40.0 | 0.453 | 0.124 | 0.423 | 0.0101 |
| prompt-only | 32 | 0.487 | 0.410 | 0.403 | 70.0 | 40.0 | 0.487 | 0.142 | 0.370 | 0.0106 |
| no-loop | 32 | 0.512 | 0.392 | 0.403 | 83.7 | 40.0 | 0.512 | 0.155 | 0.332 | 0.0079 |
| list-first | 32 | 0.514 | 0.415 | 0.417 | 74.7 | 40.0 | 0.514 | 0.148 | 0.338 |  |
| list-first lenient | 32 | 0.571 | 0.368 | 0.408 | 96.6 | 40.0 | 0.571 | 0.129 | 0.299 |  |

| comparison | recall | F1 |
|---|---|---|
| list-first − no-loop | +0.001 [-0.019, +0.022] 10/14 p=0.541 (n=32) | +0.013 [-0.002, +0.028] 19/12 p=0.281 (n=32) |
| list-first − prompt-only | +0.026 [+0.005, +0.050] 18/9 p=0.122 (n=32) | +0.014 [+0.000, +0.028] 18/13 p=0.473 (n=32) |
| list-first − agent | +0.060 [+0.031, +0.096] 23/4 p=0.000311 (n=32) | +0.014 [-0.006, +0.034] 17/15 p=0.86 (n=32) |
| list-first lenient − no-loop | +0.059 [+0.034, +0.087] 21/5 p=0.00249 (n=32) | +0.004 [-0.008, +0.017] 16/16 p=1 (n=32) |
| list-first lenient − list-first | +0.057 [+0.039, +0.078] 25/2 p=5.65e-06 (n=32) | -0.009 [-0.026, +0.007] 12/20 p=0.215 (n=32) |

Same as the no-loop run up to the handoff: 64/64 episodes. Episodes with a model error: 1/64.

## qwen3-32b

| arm | reviews | recall | precision | F1 | included | spend | found | rejected | never shown | USD per episode |
|---|---|---|---|---|---|---|---|---|---|---|
| agent | 32 | 0.341 | 0.270 | 0.251 | 79.8 | 28.6 | 0.341 | 0.066 | 0.593 | 0.0048 |
| prompt-only | 32 | 0.414 | 0.226 | 0.253 | 106.9 | 38.4 | 0.414 | 0.117 | 0.468 | 0.0089 |
| no-loop | 32 | 0.517 | 0.203 | 0.258 | 157.4 | 40.0 | 0.517 | 0.089 | 0.394 | 0.0039 |
| list-first | 32 | 0.483 | 0.210 | 0.257 | 132.3 | 39.1 | 0.483 | 0.089 | 0.428 |  |
| list-first lenient | 32 | 0.494 | 0.185 | 0.234 | 154.7 | 39.6 | 0.494 | 0.082 | 0.425 |  |

| comparison | recall | F1 |
|---|---|---|
| list-first − no-loop | -0.034 [-0.058, -0.010] 5/20 p=0.00408 (n=32) | -0.001 [-0.016, +0.013] 16/16 p=1 (n=32) |
| list-first − prompt-only | +0.068 [+0.033, +0.110] 23/6 p=0.00232 (n=32) | +0.004 [-0.010, +0.018] 17/14 p=0.72 (n=32) |
| list-first − agent | +0.142 [+0.091, +0.198] 27/4 p=3.4e-05 (n=32) | +0.007 [-0.022, +0.036] 15/17 p=0.86 (n=32) |
| list-first lenient − no-loop | -0.023 [-0.043, +0.001] 5/20 p=0.00408 (n=32) | -0.024 [-0.035, -0.014] 8/24 p=0.007 (n=32) |
| list-first lenient − list-first | +0.011 [-0.008, +0.030] 15/13 p=0.851 (n=32) | -0.023 [-0.035, -0.012] 9/23 p=0.0201 (n=32) |

Same as the no-loop run up to the handoff: 64/64 episodes. Episodes with a model error: 2/64.


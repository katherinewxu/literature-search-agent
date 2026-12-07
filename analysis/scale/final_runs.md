# Final runs: Sonnet 5.5 held-out, T=0.7 repeats, CLEF lenient (B=40)

## Sonnet 5.5, closed graph, T=0, transfer, 24 reviews

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 24 | 0.561 | 0.441 | 0.447 | 89.8 | 37.8 |
| no-stop | 24 | 0.563 | 0.438 | 0.447 | 91.5 | 40.0 |
| prompt-only | 24 | 0.559 | 0.445 | 0.444 | 91.2 | 40.0 |
| lenient | 24 | 0.663 | 0.286 | 0.357 | 161.1 | 40.0 |
| no-loop | 24 | 0.618 | 0.309 | 0.370 | 140.4 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.003 [+0.001, +0.005] 5/0 p=0.0625 (n=24) | -0.000 [-0.003, +0.002] 5/12 p=0.143 (n=24) |
| prompt-only − agent | -0.001 [-0.027, +0.024] 9/10 p=1 (n=24) | -0.003 [-0.018, +0.011] 10/14 p=0.541 (n=24) |
| no-loop − agent | +0.057 [+0.022, +0.095] 16/6 p=0.0525 (n=24) | -0.077 [-0.116, -0.039] 5/19 p=0.00661 (n=24) |
| prompt-only − no-loop | -0.058 [-0.100, -0.016] 6/17 p=0.0347 (n=24) | +0.073 [+0.039, +0.110] 19/5 p=0.00661 (n=24) |
| lenient − prompt-only | +0.103 [+0.061, +0.147] 20/1 p=2.1e-05 (n=24) | -0.087 [-0.126, -0.050] 3/21 p=0.000277 (n=24) |
| lenient − no-loop | +0.045 [+0.013, +0.082] 13/6 p=0.167 (n=24) | -0.013 [-0.032, +0.006] 7/17 p=0.0639 (n=24) |

- No-stop run: asked to stop early in 23/24 runs; recall after continuing − at first STOP +0.003 [+0.001, +0.005] 5/0 p=0.0625 (n=24).
- Equal spend, agent − list: recall -0.055 [-0.092, -0.020] 6/16 p=0.0525 (n=24); F1 +0.072 [+0.037, +0.109] 19/5 p=0.00661 (n=24).
- Equal spend, prompt-only − list: recall -0.058 [-0.099, -0.016] 6/17 p=0.0347 (n=24); F1 +0.073 [+0.040, +0.110] 19/5 p=0.00661 (n=24).
- Equal inclusion count, agent − list: recall +0.090 [+0.064, +0.120] 23/0 p=2.38e-07 (n=24).
- Gold shown at equal spend: agent 0.697, list 0.681; list − agent -0.016 [-0.040, +0.009] 6/14 p=0.115 (n=24).
- Frozen rule on prompt-only: keeps 95.3% of full-budget recall, spend 33.1 vs 40.0; rule − agent's own stop -0.028 [-0.057, -0.002] 8/13 p=0.383 (n=24).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.561 | 0.137 | 0.303 |
| no-stop | 0.563 | 0.139 | 0.298 |
| prompt-only | 0.559 | 0.154 | 0.287 |
| lenient | 0.663 | 0.043 | 0.294 |
| no-loop | 0.618 | 0.067 | 0.316 |

## Sonnet 5.5, closed graph, T=0, eval, 8 reviews

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 8 | 0.666 | 0.415 | 0.491 | 64.2 | 37.5 |
| no-stop | 8 | 0.667 | 0.410 | 0.489 | 65.6 | 40.0 |
| prompt-only | 8 | 0.622 | 0.437 | 0.488 | 57.5 | 40.0 |
| lenient | 8 | 0.723 | 0.218 | 0.324 | 128.4 | 40.0 |
| no-loop | 8 | 0.714 | 0.261 | 0.372 | 107.6 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.001 [+0.000, +0.004] 1/0 p=1 (n=8) | -0.002 [-0.004, -0.000] 0/4 p=0.125 (n=8) |
| prompt-only − agent | -0.044 [-0.098, +0.012] 2/4 p=0.688 (n=8) | -0.003 [-0.036, +0.031] 4/4 p=1 (n=8) |
| no-loop − agent | +0.049 [-0.004, +0.118] 5/1 p=0.219 (n=8) | -0.119 [-0.186, -0.055] 1/7 p=0.0703 (n=8) |
| prompt-only − no-loop | -0.092 [-0.143, -0.033] 2/6 p=0.289 (n=8) | +0.116 [+0.054, +0.185] 7/1 p=0.0703 (n=8) |
| lenient − prompt-only | +0.100 [+0.029, +0.173] 6/1 p=0.125 (n=8) | -0.164 [-0.262, -0.071] 1/7 p=0.0703 (n=8) |
| lenient − no-loop | +0.008 [-0.039, +0.055] 4/3 p=1 (n=8) | -0.048 [-0.081, -0.013] 2/6 p=0.289 (n=8) |

- No-stop run: asked to stop early in 8/8 runs; recall after continuing − at first STOP +0.001 [+0.000, +0.004] 1/0 p=1 (n=8).
- Equal spend, agent − list: recall -0.042 [-0.112, +0.013] 2/5 p=0.453 (n=8); F1 +0.118 [+0.053, +0.187] 7/1 p=0.0703 (n=8).
- Equal spend, prompt-only − list: recall -0.092 [-0.142, -0.032] 2/6 p=0.289 (n=8); F1 +0.116 [+0.052, +0.188] 7/1 p=0.0703 (n=8).
- Equal inclusion count, agent − list: recall +0.150 [+0.077, +0.241] 8/0 p=0.00781 (n=8).
- Gold shown at equal spend: agent 0.773, list 0.746; list − agent -0.027 [-0.101, +0.036] 2/3 p=1 (n=8).
- Frozen rule on prompt-only: keeps 95.3% of full-budget recall, spend 27.5 vs 40.0; rule − agent's own stop -0.073 [-0.143, -0.009] 2/5 p=0.453 (n=8).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.666 | 0.107 | 0.227 |
| no-stop | 0.667 | 0.107 | 0.226 |
| prompt-only | 0.622 | 0.154 | 0.224 |
| lenient | 0.723 | 0.052 | 0.226 |
| no-loop | 0.714 | 0.038 | 0.247 |

## Sonnet 5.5, closed graph, T=0, pooled, 32 held-out reviews

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 32 | 0.587 | 0.435 | 0.458 | 83.4 | 37.8 |
| no-stop | 32 | 0.589 | 0.431 | 0.457 | 85.0 | 40.0 |
| prompt-only | 32 | 0.575 | 0.443 | 0.455 | 82.8 | 40.0 |
| lenient | 32 | 0.678 | 0.269 | 0.349 | 152.9 | 40.0 |
| no-loop | 32 | 0.642 | 0.297 | 0.371 | 132.2 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.002 [+0.001, +0.004] 6/0 p=0.0312 (n=32) | -0.001 [-0.003, +0.001] 5/16 p=0.0266 (n=32) |
| prompt-only − agent | -0.012 [-0.036, +0.012] 11/14 p=0.69 (n=32) | -0.003 [-0.018, +0.011] 14/18 p=0.597 (n=32) |
| no-loop − agent | +0.055 [+0.025, +0.086] 21/7 p=0.0125 (n=32) | -0.087 [-0.122, -0.054] 6/26 p=0.000535 (n=32) |
| prompt-only − no-loop | -0.067 [-0.101, -0.032] 8/23 p=0.0107 (n=32) | +0.084 [+0.054, +0.117] 26/6 p=0.000535 (n=32) |
| lenient − prompt-only | +0.103 [+0.067, +0.140] 26/2 p=3.03e-06 (n=32) | -0.106 [-0.146, -0.068] 4/28 p=1.93e-05 (n=32) |
| lenient − no-loop | +0.036 [+0.009, +0.066] 17/9 p=0.169 (n=32) | -0.022 [-0.039, -0.004] 9/23 p=0.0201 (n=32) |

- No-stop run: asked to stop early in 31/32 runs; recall after continuing − at first STOP +0.002 [+0.001, +0.004] 6/0 p=0.0312 (n=32).
- Equal spend, agent − list: recall -0.051 [-0.084, -0.021] 8/21 p=0.0241 (n=32); F1 +0.084 [+0.051, +0.117] 26/6 p=0.000535 (n=32).
- Equal spend, prompt-only − list: recall -0.067 [-0.101, -0.032] 8/23 p=0.0107 (n=32); F1 +0.084 [+0.054, +0.117] 26/6 p=0.000535 (n=32).
- Equal inclusion count, agent − list: recall +0.105 [+0.076, +0.138] 31/0 p=9.31e-10 (n=32).
- Gold shown at equal spend: agent 0.716, list 0.698; list − agent -0.019 [-0.044, +0.006] 8/17 p=0.108 (n=32).
- Frozen rule on prompt-only: keeps 95.3% of full-budget recall, spend 31.7 vs 40.0; rule − agent's own stop -0.039 [-0.068, -0.013] 10/18 p=0.185 (n=32).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.587 | 0.129 | 0.284 |
| no-stop | 0.589 | 0.131 | 0.280 |
| prompt-only | 0.575 | 0.154 | 0.271 |
| lenient | 0.678 | 0.045 | 0.277 |
| no-loop | 0.642 | 0.060 | 0.299 |

## deepseek-v4.1-flash, closed graph, T=0.7, two runs, 32 held-out reviews

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 32 | 0.444 | 0.425 | 0.385 | 70.1 | 33.2 |
| no-stop | 32 | 0.457 | 0.407 | 0.382 | 77.5 | 40.0 |
| prompt-only | 32 | 0.506 | 0.393 | 0.392 | 85.9 | 39.5 |
| no-loop | 32 | 0.548 | 0.308 | 0.354 | 114.8 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.013 [-0.001, +0.026] 15/5 p=0.0414 (n=32) | -0.003 [-0.012, +0.006] 15/13 p=0.851 (n=32) |
| prompt-only − agent | +0.062 [+0.041, +0.084] 24/7 p=0.00333 (n=32) | +0.007 [-0.008, +0.023] 17/15 p=0.86 (n=32) |
| no-loop − agent | +0.104 [+0.060, +0.151] 25/6 p=0.000878 (n=32) | -0.031 [-0.068, +0.005] 13/19 p=0.377 (n=32) |
| prompt-only − no-loop | -0.042 [-0.085, -0.001] 10/18 p=0.185 (n=32) | +0.039 [+0.012, +0.065] 25/7 p=0.0021 (n=32) |

| arm | T=0 recall | T=0.7 run 1 | run 2 | SD of the mean between runs | mean per-review abs. difference |
|---|---|---|---|---|---|
| agent | 0.469 | 0.441 | 0.447 | 0.004 | 0.067 |
| no-stop | 0.476 | 0.457 | 0.456 | 0.001 | 0.063 |
| prompt-only | 0.502 | 0.506 | 0.505 | 0.001 | 0.057 |
| no-loop | 0.549 | 0.550 | 0.545 | 0.003 | 0.053 |

- No-stop run: asked to stop early in 64/64 runs; recall after continuing − at first STOP +0.022 [+0.013, +0.033] 21/0 p=9.54e-07 (n=32).
- Equal spend, agent − list: recall -0.074 [-0.116, -0.036] 8/23 p=0.0107 (n=32); F1 +0.031 [-0.002, +0.066] 21/11 p=0.11 (n=32).
- Equal spend, prompt-only − list: recall -0.040 [-0.083, +0.000] 11/17 p=0.345 (n=32); F1 +0.039 [+0.012, +0.065] 24/8 p=0.007 (n=32).
- Equal inclusion count, agent − list: recall +0.058 [+0.030, +0.088] 22/9 p=0.0294 (n=32).
- Gold shown at equal spend: agent 0.624, list 0.621; list − agent -0.003 [-0.028, +0.022] 14/14 p=1 (n=32).
- Frozen rule on prompt-only: keeps 95.3% of full-budget recall, spend 30.4 vs 39.5; rule − agent's own stop +0.038 [+0.014, +0.063] 19/12 p=0.281 (n=32).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.444 | 0.180 | 0.376 |
| no-stop | 0.457 | 0.213 | 0.331 |
| prompt-only | 0.506 | 0.182 | 0.313 |
| no-loop | 0.548 | 0.114 | 0.338 |

## gpt-6-luna, closed graph, T=0.7, two runs, 32 held-out reviews

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 32 | 0.434 | 0.452 | 0.394 | 53.7 | 40.0 |
| no-stop | 32 | 0.437 | 0.449 | 0.397 | 55.3 | 40.0 |
| prompt-only | 32 | 0.464 | 0.426 | 0.398 | 64.6 | 39.9 |
| no-loop | 32 | 0.513 | 0.394 | 0.404 | 81.8 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.003 [-0.012, +0.020] 16/14 p=0.856 (n=32) | +0.003 [-0.009, +0.016] 16/16 p=1 (n=32) |
| prompt-only − agent | +0.030 [+0.011, +0.049] 22/6 p=0.00372 (n=32) | +0.004 [-0.014, +0.021] 17/15 p=0.86 (n=32) |
| no-loop − agent | +0.079 [+0.049, +0.108] 23/5 p=0.000912 (n=32) | +0.010 [-0.015, +0.036] 15/17 p=0.86 (n=32) |
| prompt-only − no-loop | -0.048 [-0.078, -0.021] 8/22 p=0.0161 (n=32) | -0.006 [-0.028, +0.014] 20/12 p=0.215 (n=32) |

| arm | T=0 recall | T=0.7 run 1 | run 2 | SD of the mean between runs | mean per-review abs. difference |
|---|---|---|---|---|---|
| agent | 0.453 | 0.441 | 0.427 | 0.010 | 0.046 |
| no-stop | 0.440 | 0.428 | 0.446 | 0.012 | 0.054 |
| prompt-only | 0.487 | 0.469 | 0.459 | 0.007 | 0.041 |
| no-loop | 0.512 | 0.514 | 0.511 | 0.003 | 0.046 |

- No-stop run: asked to stop early in 4/64 runs; recall after continuing − at first STOP +0.004 [+0.000, +0.010] 3/0 p=0.25 (n=32).
- Equal spend, agent − list: recall -0.079 [-0.108, -0.048] 6/23 p=0.00232 (n=32); F1 -0.010 [-0.036, +0.014] 17/15 p=0.86 (n=32).
- Equal spend, prompt-only − list: recall -0.048 [-0.078, -0.021] 8/22 p=0.0161 (n=32); F1 -0.006 [-0.028, +0.014] 20/12 p=0.215 (n=32).
- Equal inclusion count, agent − list: recall +0.026 [+0.008, +0.045] 20/11 p=0.15 (n=32).
- Gold shown at equal spend: agent 0.568, list 0.674; list − agent +0.106 [+0.075, +0.137] 26/3 p=1.52e-05 (n=32).
- Frozen rule on prompt-only: keeps 94.4% of full-budget recall, spend 32.8 vs 39.9; rule − agent's own stop +0.004 [-0.018, +0.026] 15/13 p=0.851 (n=32).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.434 | 0.134 | 0.432 |
| no-stop | 0.437 | 0.140 | 0.423 |
| prompt-only | 0.464 | 0.153 | 0.383 |
| no-loop | 0.513 | 0.162 | 0.325 |

## qwen3-32b, closed graph, T=0.7, two runs, 32 held-out reviews

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 32 | 0.270 | 0.317 | 0.248 | 53.5 | 20.0 |
| no-stop | 32 | 0.385 | 0.246 | 0.262 | 90.8 | 38.5 |
| prompt-only | 32 | 0.409 | 0.231 | 0.253 | 95.0 | 37.8 |
| no-loop | 32 | 0.512 | 0.209 | 0.265 | 153.0 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.116 [+0.079, +0.156] 29/2 p=4.63e-07 (n=32) | +0.014 [-0.012, +0.038] 19/13 p=0.377 (n=32) |
| prompt-only − agent | +0.139 [+0.096, +0.187] 29/3 p=2.56e-06 (n=32) | +0.005 [-0.023, +0.030] 16/16 p=1 (n=32) |
| no-loop − agent | +0.243 [+0.200, +0.285] 32/0 p=4.66e-10 (n=32) | +0.017 [-0.021, +0.051] 19/13 p=0.377 (n=32) |
| prompt-only − no-loop | -0.103 [-0.135, -0.073] 4/28 p=1.93e-05 (n=32) | -0.012 [-0.033, +0.009] 16/16 p=1 (n=32) |

| arm | T=0 recall | T=0.7 run 1 | run 2 | SD of the mean between runs | mean per-review abs. difference |
|---|---|---|---|---|---|
| agent | 0.341 | 0.244 | 0.295 | 0.036 | 0.107 |
| no-stop | 0.411 | 0.385 | 0.386 | 0.001 | 0.092 |
| prompt-only | 0.414 | 0.415 | 0.403 | 0.008 | 0.066 |
| no-loop | 0.517 | 0.504 | 0.520 | 0.012 | 0.048 |

- No-stop run: asked to stop early in 60/64 runs; recall after continuing − at first STOP +0.118 [+0.085, +0.152] 30/0 p=1.86e-09 (n=32).
- Equal spend, agent − list: recall -0.102 [-0.132, -0.074] 0/32 p=4.66e-10 (n=32); F1 -0.008 [-0.028, +0.011] 13/19 p=0.377 (n=32).
- Equal spend, prompt-only − list: recall -0.093 [-0.127, -0.061] 5/27 p=0.000113 (n=32); F1 -0.008 [-0.028, +0.012] 15/17 p=0.86 (n=32).
- Equal inclusion count, agent − list: recall +0.013 [-0.009, +0.034] 20/9 p=0.0614 (n=32).
- Gold shown at equal spend: agent 0.329, list 0.429; list − agent +0.099 [+0.068, +0.138] 29/3 p=2.56e-06 (n=32).
- Frozen rule on prompt-only: keeps 95.8% of full-budget recall, spend 33.8 vs 37.8; rule − agent's own stop +0.122 [+0.078, +0.169] 25/4 p=0.000104 (n=32).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.270 | 0.060 | 0.671 |
| no-stop | 0.385 | 0.111 | 0.504 |
| prompt-only | 0.409 | 0.113 | 0.478 |
| no-loop | 0.512 | 0.092 | 0.396 |

## CLEF TAR 2017, haiku-5.5, T=0, 26 topics

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 26 | 0.697 | 0.200 | 0.282 | 66.2 | 26.0 |
| no-stop | 26 | 0.715 | 0.191 | 0.271 | 76.8 | 40.0 |
| prompt-only | 26 | 0.750 | 0.183 | 0.263 | 85.0 | 39.4 |
| lenient | 26 | 0.868 | 0.089 | 0.156 | 164.4 | 39.4 |
| no-loop | 26 | 0.691 | 0.144 | 0.228 | 82.1 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.019 [-0.004, +0.046] 7/3 p=0.344 (n=26) | -0.011 [-0.026, +0.008] 7/15 p=0.134 (n=26) |
| prompt-only − agent | +0.054 [+0.012, +0.098] 12/4 p=0.0768 (n=26) | -0.020 [-0.044, +0.007] 9/17 p=0.169 (n=26) |
| no-loop − agent | -0.006 [-0.060, +0.047] 9/10 p=1 (n=26) | -0.054 [-0.100, -0.015] 7/19 p=0.029 (n=26) |
| prompt-only − no-loop | +0.059 [+0.014, +0.107] 13/4 p=0.049 (n=26) | +0.034 [-0.006, +0.080] 16/9 p=0.23 (n=26) |
| lenient − prompt-only | +0.117 [+0.071, +0.169] 16/0 p=3.05e-05 (n=26) | -0.107 [-0.152, -0.069] 0/26 p=2.98e-08 (n=26) |
| lenient − no-loop | +0.177 [+0.124, +0.232] 21/0 p=9.54e-07 (n=26) | -0.072 [-0.099, -0.045] 2/24 p=1.05e-05 (n=26) |

Frozen rule on lenient: keeps 100.0% of full-budget recall, spend 34.7 vs 39.4.

## CLEF TAR 2017, deepseek-v4.1-flash, T=0, 26 topics

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 26 | 0.662 | 0.287 | 0.343 | 54.7 | 33.3 |
| no-stop | 26 | 0.682 | 0.285 | 0.349 | 55.7 | 40.0 |
| prompt-only | 26 | 0.694 | 0.267 | 0.339 | 63.0 | 39.4 |
| lenient | 26 | 0.806 | 0.153 | 0.231 | 115.2 | 39.8 |
| no-loop | 26 | 0.692 | 0.222 | 0.304 | 62.7 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.020 [-0.016, +0.064] 6/5 p=1 (n=26) | +0.006 [-0.009, +0.021] 10/10 p=1 (n=26) |
| prompt-only − agent | +0.032 [-0.007, +0.078] 10/4 p=0.18 (n=26) | -0.004 [-0.029, +0.024] 9/16 p=0.23 (n=26) |
| no-loop − agent | +0.031 [-0.016, +0.080] 9/6 p=0.607 (n=26) | -0.039 [-0.076, -0.006] 9/16 p=0.23 (n=26) |
| prompt-only − no-loop | +0.001 [-0.055, +0.051] 8/7 p=1 (n=26) | +0.035 [-0.000, +0.074] 15/10 p=0.424 (n=26) |
| lenient − prompt-only | +0.113 [+0.069, +0.162] 17/0 p=1.53e-05 (n=26) | -0.108 [-0.172, -0.057] 3/23 p=8.8e-05 (n=26) |
| lenient − no-loop | +0.114 [+0.073, +0.155] 16/0 p=3.05e-05 (n=26) | -0.073 [-0.110, -0.041] 4/22 p=0.000534 (n=26) |

Frozen rule on lenient: keeps 98.8% of full-budget recall, spend 31.7 vs 39.8.

## CLEF TAR 2017, gpt-6-luna, T=0, 26 topics

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 26 | 0.662 | 0.303 | 0.386 | 39.7 | 39.8 |
| no-stop | 26 | 0.659 | 0.304 | 0.389 | 38.4 | 40.0 |
| prompt-only | 26 | 0.674 | 0.281 | 0.368 | 44.2 | 40.0 |
| lenient | 26 | 0.748 | 0.221 | 0.316 | 64.3 | 40.0 |
| no-loop | 26 | 0.633 | 0.292 | 0.370 | 45.7 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | -0.004 [-0.043, +0.035] 6/9 p=0.607 (n=26) | +0.003 [-0.021, +0.031] 9/14 p=0.405 (n=26) |
| prompt-only − agent | +0.012 [-0.028, +0.050] 8/5 p=0.581 (n=26) | -0.017 [-0.035, +0.002] 7/17 p=0.0639 (n=26) |
| no-loop − agent | -0.030 [-0.082, +0.017] 7/8 p=1 (n=26) | -0.016 [-0.040, +0.009] 8/16 p=0.152 (n=26) |
| prompt-only − no-loop | +0.041 [-0.015, +0.099] 12/6 p=0.238 (n=26) | -0.001 [-0.034, +0.029] 13/13 p=1 (n=26) |
| lenient − prompt-only | +0.074 [+0.033, +0.123] 11/1 p=0.00635 (n=26) | -0.052 [-0.074, -0.029] 4/22 p=0.000534 (n=26) |
| lenient − no-loop | +0.115 [+0.065, +0.165] 18/2 p=0.000402 (n=26) | -0.053 [-0.080, -0.030] 4/22 p=0.000534 (n=26) |

Frozen rule on lenient: keeps 98.8% of full-budget recall, spend 31.1 vs 40.0.

## CLEF TAR 2017, qwen3-32b, T=0, 26 topics

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 26 | 0.425 | 0.190 | 0.234 | 34.7 | 14.0 |
| no-stop | 26 | 0.602 | 0.126 | 0.197 | 74.6 | 37.1 |
| prompt-only | 26 | 0.637 | 0.134 | 0.205 | 74.2 | 36.0 |
| lenient | 26 | 0.673 | 0.083 | 0.142 | 124.4 | 37.6 |
| no-loop | 26 | 0.648 | 0.110 | 0.177 | 100.8 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.177 [+0.109, +0.248] 19/3 p=0.000855 (n=26) | -0.036 [-0.074, -0.001] 9/17 p=0.169 (n=26) |
| prompt-only − agent | +0.212 [+0.143, +0.283] 20/1 p=2.1e-05 (n=26) | -0.029 [-0.066, +0.010] 12/14 p=0.845 (n=26) |
| no-loop − agent | +0.223 [+0.161, +0.287] 20/0 p=1.91e-06 (n=26) | -0.057 [-0.091, -0.024] 7/18 p=0.0433 (n=26) |
| prompt-only − no-loop | -0.011 [-0.069, +0.049] 8/10 p=0.815 (n=26) | +0.028 [+0.011, +0.045] 19/7 p=0.029 (n=26) |
| lenient − prompt-only | +0.036 [-0.039, +0.100] 12/5 p=0.143 (n=26) | -0.063 [-0.090, -0.041] 1/25 p=8.05e-07 (n=26) |
| lenient − no-loop | +0.025 [-0.046, +0.089] 13/6 p=0.167 (n=26) | -0.035 [-0.059, -0.014] 6/20 p=0.00936 (n=26) |

Frozen rule on lenient: keeps 100.0% of full-budget recall, spend 34.4 vs 37.6.

## CLEF TAR 2017, Sonnet 5.5, T=0, 26 topics

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 26 | 0.704 | 0.401 | 0.455 | 42.7 | 30.6 |
| no-stop | 26 | 0.712 | 0.386 | 0.443 | 45.8 | 40.0 |
| prompt-only | 26 | 0.724 | 0.370 | 0.436 | 49.5 | 40.0 |
| lenient | 26 | 0.852 | 0.173 | 0.261 | 105.1 | 40.0 |
| no-loop | 26 | 0.764 | 0.231 | 0.325 | 63.6 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.008 [-0.031, +0.044] 7/3 p=0.344 (n=26) | -0.011 [-0.033, +0.008] 10/12 p=0.832 (n=26) |
| prompt-only − agent | +0.020 [-0.009, +0.055] 6/4 p=0.754 (n=26) | -0.018 [-0.040, +0.003] 8/14 p=0.286 (n=26) |
| no-loop − agent | +0.060 [+0.005, +0.117] 14/4 p=0.0309 (n=26) | -0.130 [-0.183, -0.082] 2/23 p=1.94e-05 (n=26) |
| prompt-only − no-loop | -0.040 [-0.083, +0.009] 3/13 p=0.0213 (n=26) | +0.111 [+0.065, +0.163] 22/3 p=0.000157 (n=26) |
| lenient − prompt-only | +0.128 [+0.077, +0.182] 16/0 p=3.05e-05 (n=26) | -0.175 [-0.243, -0.111] 2/24 p=1.05e-05 (n=26) |
| lenient − no-loop | +0.088 [+0.047, +0.131] 12/0 p=0.000488 (n=26) | -0.064 [-0.093, -0.040] 4/22 p=0.000534 (n=26) |

- No-stop run: asked to stop early in 26/26 runs; recall after continuing − at first STOP +0.015 [+0.001, +0.032] 4/0 p=0.125 (n=26).
- Equal spend, agent − list: recall -0.055 [-0.112, +0.001] 5/13 p=0.0963 (n=26); F1 +0.119 [+0.073, +0.170] 23/2 p=1.94e-05 (n=26).
- Equal spend, prompt-only − list: recall -0.040 [-0.083, +0.008] 3/13 p=0.0213 (n=26); F1 +0.111 [+0.065, +0.163] 22/3 p=0.000157 (n=26).
- Equal inclusion count, agent − list: recall +0.092 [+0.026, +0.157] 16/3 p=0.00443 (n=26).
- Gold shown at equal spend: agent 0.898, list 0.879; list − agent -0.019 [-0.044, +0.005] 3/7 p=0.344 (n=26).
- Frozen rule on prompt-only: keeps 98.2% of full-budget recall, spend 26.0 vs 40.0; rule − agent's own stop +0.008 [-0.026, +0.045] 6/7 p=1 (n=26).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.704 | 0.195 | 0.102 |
| no-stop | 0.712 | 0.206 | 0.082 |
| prompt-only | 0.724 | 0.178 | 0.098 |
| lenient | 0.852 | 0.076 | 0.072 |
| no-loop | 0.764 | 0.128 | 0.108 |

## Sonnet 5.5, closed graph, T=0, training split, 35 reviews with all five arms (39 started, 40 planned)

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 35 | 0.547 | 0.407 | 0.430 | 94.3 | 38.0 |
| no-stop | 35 | 0.551 | 0.403 | 0.428 | 95.9 | 40.0 |
| prompt-only | 35 | 0.536 | 0.398 | 0.416 | 92.7 | 40.0 |
| lenient | 35 | 0.626 | 0.254 | 0.331 | 168.3 | 40.0 |
| no-loop | 35 | 0.580 | 0.282 | 0.353 | 137.3 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.004 [+0.001, +0.008] 7/0 p=0.0156 (n=35) | -0.002 [-0.004, +0.001] 5/20 p=0.00408 (n=35) |
| prompt-only − agent | -0.011 [-0.042, +0.020] 11/19 p=0.2 (n=35) | -0.013 [-0.032, +0.003] 12/21 p=0.163 (n=35) |
| no-loop − agent | +0.033 [-0.015, +0.079] 20/12 p=0.215 (n=35) | -0.076 [-0.105, -0.050] 6/29 p=0.000117 (n=35) |
| prompt-only − no-loop | -0.044 [-0.091, +0.002] 12/22 p=0.121 (n=35) | +0.063 [+0.038, +0.089] 28/7 p=0.000508 (n=35) |
| lenient − prompt-only | +0.090 [+0.055, +0.127] 27/4 p=3.4e-05 (n=35) | -0.085 [-0.118, -0.054] 6/29 p=0.000117 (n=35) |
| lenient − no-loop | +0.046 [+0.010, +0.083] 21/11 p=0.11 (n=35) | -0.022 [-0.047, +0.000] 10/25 p=0.0167 (n=35) |

- No-stop run: asked to stop early in 34/35 runs; recall after continuing − at first STOP +0.004 [+0.001, +0.008] 7/0 p=0.0156 (n=35).
- Equal spend, agent − list: recall -0.026 [-0.073, +0.021] 13/20 p=0.296 (n=35); F1 +0.077 [+0.051, +0.105] 28/7 p=0.000508 (n=35).
- Equal spend, prompt-only − list: recall -0.044 [-0.089, +0.000] 12/22 p=0.121 (n=35); F1 +0.063 [+0.037, +0.088] 28/7 p=0.000508 (n=35).
- Equal inclusion count, agent − list: recall +0.113 [+0.078, +0.150] 29/5 p=3.86e-05 (n=35).
- Gold shown at equal spend: agent 0.684, list 0.630; list − agent -0.054 [-0.088, -0.021] 9/19 p=0.0872 (n=35).
- Frozen rule on prompt-only: keeps 96.4% of full-budget recall, spend 33.4 vs 40.0; rule − agent's own stop -0.030 [-0.063, +0.001] 11/21 p=0.11 (n=35).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.547 | 0.137 | 0.316 |
| no-stop | 0.551 | 0.139 | 0.309 |
| prompt-only | 0.536 | 0.157 | 0.307 |
| lenient | 0.626 | 0.060 | 0.315 |
| no-loop | 0.580 | 0.057 | 0.363 |

## Sonnet 5.5, closed graph, T=0, held-out + training, 67 reviews

| arm | reviews | recall | precision | F1 | included | spend |
|---|---|---|---|---|---|---|
| agent | 67 | 0.566 | 0.420 | 0.443 | 89.1 | 37.9 |
| no-stop | 67 | 0.569 | 0.416 | 0.442 | 90.7 | 40.0 |
| prompt-only | 67 | 0.555 | 0.419 | 0.435 | 88.0 | 40.0 |
| lenient | 67 | 0.650 | 0.261 | 0.340 | 160.9 | 40.0 |
| no-loop | 67 | 0.610 | 0.289 | 0.362 | 134.9 | 40.0 |

| comparison | recall | F1 |
|---|---|---|
| no-stop − agent | +0.003 [+0.001, +0.005] 13/0 p=0.000244 (n=67) | -0.001 [-0.003, +0.000] 10/36 p=0.000156 (n=67) |
| prompt-only − agent | -0.011 [-0.031, +0.009] 22/33 p=0.177 (n=67) | -0.008 [-0.020, +0.003] 26/39 p=0.136 (n=67) |
| no-loop − agent | +0.043 [+0.015, +0.073] 41/19 p=0.00622 (n=67) | -0.082 [-0.104, -0.061] 12/55 p=1.03e-07 (n=67) |
| prompt-only − no-loop | -0.055 [-0.083, -0.025] 20/45 p=0.00263 (n=67) | +0.073 [+0.053, +0.094] 54/13 p=4.47e-07 (n=67) |
| lenient − prompt-only | +0.096 [+0.070, +0.122] 53/6 p=1.75e-10 (n=67) | -0.095 [-0.121, -0.071] 10/57 p=4.04e-09 (n=67) |
| lenient − no-loop | +0.041 [+0.018, +0.065] 38/20 p=0.0247 (n=67) | -0.022 [-0.037, -0.008] 19/48 p=0.000522 (n=67) |

- No-stop run: asked to stop early in 65/67 runs; recall after continuing − at first STOP +0.003 [+0.002, +0.005] 13/0 p=0.000244 (n=67).
- Equal spend, agent − list: recall -0.038 [-0.067, -0.009] 21/41 p=0.0151 (n=67); F1 +0.080 [+0.059, +0.101] 54/13 p=4.47e-07 (n=67).
- Equal spend, prompt-only − list: recall -0.055 [-0.084, -0.026] 20/45 p=0.00263 (n=67); F1 +0.073 [+0.053, +0.094] 54/13 p=4.47e-07 (n=67).
- Equal inclusion count, agent − list: recall +0.109 [+0.086, +0.134] 60/5 p=4.87e-13 (n=67).
- Gold shown at equal spend: agent 0.699, list 0.662; list − agent -0.037 [-0.059, -0.016] 17/36 p=0.0127 (n=67).
- Frozen rule on prompt-only: keeps 95.9% of full-budget recall, spend 32.6 vs 40.0; rule − agent's own stop -0.034 [-0.056, -0.013] 21/39 p=0.0273 (n=67).

| arm | found | rejected | never shown |
|---|---|---|---|
| agent | 0.566 | 0.133 | 0.301 |
| no-stop | 0.569 | 0.135 | 0.295 |
| prompt-only | 0.555 | 0.155 | 0.290 |
| lenient | 0.650 | 0.053 | 0.297 |
| no-loop | 0.610 | 0.058 | 0.332 |

## Sonnet 5.5 API cost per episode, closed graph

| arm | episodes | API cost per episode (USD) |
|---|---|---|
| agent | 71 | 0.268 |
| no-stop | 70 | 0.284 |
| prompt-only | 67 | 0.285 |
| lenient | 67 | 0.262 |
| no-loop | 67 | 0.160 |

Turns priced from the cached usage record: 13581; estimated from length: 0.

## Sonnet 5.5 API cost per episode, CLEF

| arm | episodes | API cost per episode (USD) |
|---|---|---|
| agent | 26 | 0.195 |
| no-stop | 26 | 0.245 |
| prompt-only | 26 | 0.244 |
| lenient | 26 | 0.240 |
| no-loop | 26 | 0.127 |

Turns priced from the cached usage record: 4804; estimated from length: 0.


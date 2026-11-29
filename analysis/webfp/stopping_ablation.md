# Stopping ablation (closed graph; web rows: live OpenAlex)

## Haiku, transfer, B=20

| arm | n | recall | precision | f1 | included_count | charged_cost | stops rejected | early stops honoured |
|---|---|---|---|---|---|---|---|---|
| agent | 24 | 0.370 | 0.413 | 0.343 | 55.6 | 16.5 | nan | nan |
| no-stop | 24 | 0.399 | 0.398 | 0.355 | 63.6 | 19.9 | 2.25 | 0.12 |
| no-loop | 24 | 0.462 | 0.292 | 0.310 | 99.3 | 20.0 | nan | nan |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 24 | +0.030 | [+0.015, +0.048] | 15/0 | 0.000 |
| no-stop - agent | f1 | 24 | +0.012 | [+0.001, +0.025] | 14/8 | 0.286 |
| no-stop - agent | included_count | 24 | +7.958 | [+4.958, +11.500] | 22/0 | 0.000 |
| no-stop - no-loop | recall | 24 | -0.063 | [-0.095, -0.033] | 4/15 | 0.019 |
| no-stop - no-loop | f1 | 24 | +0.045 | [+0.015, +0.078] | 17/7 | 0.064 |
| no-stop - no-loop | included_count | 24 | -35.708 | [-42.292, -29.000] | 1/23 | 0.000 |

## Haiku, transfer, B=40

| arm | n | recall | precision | f1 | included_count | charged_cost | stops rejected | early stops honoured |
|---|---|---|---|---|---|---|---|---|
| agent | 24 | 0.477 | 0.390 | 0.390 | 87.7 | 30.0 | nan | nan |
| no-stop | 24 | 0.527 | 0.353 | 0.386 | 106.1 | 39.8 | 2.83 | 0.21 |
| no-loop | 24 | 0.589 | 0.246 | 0.309 | 165.6 | 40.0 | nan | nan |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 24 | +0.051 | [+0.027, +0.079] | 17/0 | 0.000 |
| no-stop - agent | f1 | 24 | -0.004 | [-0.022, +0.010] | 14/8 | 0.286 |
| no-stop - agent | included_count | 24 | +18.417 | [+9.708, +29.083] | 22/0 | 0.000 |
| no-stop - no-loop | recall | 24 | -0.062 | [-0.089, -0.035] | 3/19 | 0.001 |
| no-stop - no-loop | f1 | 24 | +0.077 | [+0.042, +0.120] | 21/3 | 0.000 |
| no-stop - no-loop | included_count | 24 | -59.500 | [-71.917, -47.417] | 1/23 | 0.000 |

## Haiku, eval, B=20

| arm | n | recall | precision | f1 | included_count | charged_cost | stops rejected | early stops honoured |
|---|---|---|---|---|---|---|---|---|
| agent | 8 | 0.432 | 0.321 | 0.323 | 40.5 | 14.1 | nan | nan |
| no-stop | 8 | 0.538 | 0.296 | 0.358 | 56.8 | 20.0 | 2.12 | 0.00 |
| no-loop | 8 | 0.555 | 0.224 | 0.300 | 86.5 | 20.0 | nan | nan |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 8 | +0.106 | [+0.007, +0.244] | 4/0 | 0.125 |
| no-stop - agent | f1 | 8 | +0.034 | [-0.009, +0.093] | 4/4 | 1.000 |
| no-stop - agent | included_count | 8 | +16.250 | [+4.250, +33.625] | 8/0 | 0.008 |
| no-stop - no-loop | recall | 8 | -0.017 | [-0.088, +0.044] | 4/3 | 1.000 |
| no-stop - no-loop | f1 | 8 | +0.058 | [+0.012, +0.102] | 7/1 | 0.070 |
| no-stop - no-loop | included_count | 8 | -29.750 | [-45.375, -16.750] | 0/8 | 0.008 |

## Haiku, eval, B=40

| arm | n | recall | precision | f1 | included_count | charged_cost | stops rejected | early stops honoured |
|---|---|---|---|---|---|---|---|---|
| agent | 8 | 0.626 | 0.294 | 0.385 | 75.2 | 32.2 | nan | nan |
| no-stop | 8 | 0.639 | 0.280 | 0.377 | 80.6 | 39.8 | 2.50 | 0.25 |
| no-loop | 8 | 0.651 | 0.193 | 0.285 | 131.4 | 40.0 | nan | nan |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 8 | +0.013 | [+0.003, +0.026] | 3/0 | 0.250 |
| no-stop - agent | f1 | 8 | -0.008 | [-0.019, +0.001] | 2/5 | 0.453 |
| no-stop - agent | included_count | 8 | +5.375 | [+1.750, +9.625] | 7/0 | 0.016 |
| no-stop - no-loop | recall | 8 | -0.012 | [-0.059, +0.032] | 3/4 | 1.000 |
| no-stop - no-loop | f1 | 8 | +0.092 | [+0.066, +0.119] | 8/0 | 0.008 |
| no-stop - no-loop | included_count | 8 | -50.750 | [-76.375, -27.625] | 0/8 | 0.008 |

## Haiku, web transfer, B=40

| arm | n | recall | precision | f1 | included_count | charged_cost | stops rejected | early stops honoured |
|---|---|---|---|---|---|---|---|---|
| agent | 24 | 0.098 | 0.124 | 0.100 | 63.8 | 26.0 | nan | nan |
| no-stop | 24 | 0.132 | 0.113 | 0.110 | 92.4 | 39.9 | 3.12 | 0.08 |
| prompt-only | 24 | 0.143 | 0.105 | 0.106 | 102.0 | 39.4 | nan | nan |
| no-loop | 24 | 0.181 | 0.090 | 0.104 | 154.9 | 40.0 | nan | nan |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 24 | +0.034 | [+0.022, +0.047] | 18/0 | 0.000 |
| no-stop - agent | f1 | 24 | +0.010 | [+0.000, +0.020] | 14/10 | 0.541 |
| no-stop - agent | included_count | 24 | +28.583 | [+18.250, +40.917] | 24/0 | 0.000 |
| no-stop - no-loop | recall | 24 | -0.049 | [-0.074, -0.028] | 3/16 | 0.004 |
| no-stop - no-loop | f1 | 24 | +0.006 | [-0.010, +0.025] | 11/13 | 0.839 |
| no-stop - no-loop | included_count | 24 | -62.500 | [-77.708, -46.333] | 2/22 | 0.000 |
| prompt-only - agent | recall | 24 | +0.045 | [+0.018, +0.073] | 17/4 | 0.007 |
| prompt-only - agent | f1 | 24 | +0.007 | [-0.013, +0.025] | 12/12 | 1.000 |
| prompt-only - agent | included_count | 24 | +38.208 | [+26.000, +52.625] | 22/2 | 0.000 |
| prompt-only - no-stop | recall | 24 | +0.011 | [-0.013, +0.035] | 10/9 | 1.000 |
| prompt-only - no-stop | f1 | 24 | -0.003 | [-0.018, +0.009] | 11/13 | 0.839 |
| prompt-only - no-stop | included_count | 24 | +9.625 | [+4.333, +14.958] | 18/6 | 0.023 |
| prompt-only - no-loop | recall | 24 | -0.038 | [-0.067, -0.013] | 5/14 | 0.064 |
| prompt-only - no-loop | f1 | 24 | +0.003 | [-0.014, +0.020] | 12/12 | 1.000 |
| prompt-only - no-loop | included_count | 24 | -52.875 | [-68.125, -38.167] | 2/22 | 0.000 |

## Haiku, web eval, B=40

| arm | n | recall | precision | f1 | included_count | charged_cost | stops rejected | early stops honoured |
|---|---|---|---|---|---|---|---|---|
| agent | 8 | 0.171 | 0.148 | 0.137 | 28.2 | 21.2 | nan | nan |
| no-stop | 8 | 0.218 | 0.144 | 0.149 | 41.6 | 39.8 | 3.88 | 0.25 |
| prompt-only | 8 | 0.258 | 0.149 | 0.168 | 53.1 | 39.2 | nan | nan |
| no-loop | 8 | 0.368 | 0.108 | 0.160 | 105.6 | 40.0 | nan | nan |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 8 | +0.047 | [+0.008, +0.099] | 5/0 | 0.062 |
| no-stop - agent | f1 | 8 | +0.012 | [-0.006, +0.029] | 5/2 | 0.453 |
| no-stop - agent | included_count | 8 | +13.375 | [+5.250, +23.625] | 8/0 | 0.008 |
| no-stop - no-loop | recall | 8 | -0.151 | [-0.231, -0.078] | 0/8 | 0.008 |
| no-stop - no-loop | f1 | 8 | -0.011 | [-0.076, +0.060] | 3/5 | 0.727 |
| no-stop - no-loop | included_count | 8 | -64.000 | [-90.250, -42.500] | 0/8 | 0.008 |
| prompt-only - agent | recall | 8 | +0.088 | [-0.004, +0.203] | 5/2 | 0.453 |
| prompt-only - agent | f1 | 8 | +0.032 | [-0.040, +0.120] | 4/3 | 1.000 |
| prompt-only - agent | included_count | 8 | +24.875 | [+16.000, +37.750] | 8/0 | 0.008 |
| prompt-only - no-stop | recall | 8 | +0.040 | [-0.043, +0.127] | 5/2 | 0.453 |
| prompt-only - no-stop | f1 | 8 | +0.019 | [-0.049, +0.101] | 5/2 | 0.453 |
| prompt-only - no-stop | included_count | 8 | +11.500 | [+6.500, +16.750] | 8/0 | 0.008 |
| prompt-only - no-loop | recall | 8 | -0.110 | [-0.175, -0.054] | 0/7 | 0.016 |
| prompt-only - no-loop | f1 | 8 | +0.008 | [-0.062, +0.079] | 4/4 | 1.000 |
| prompt-only - no-loop | included_count | 8 | -52.500 | [-74.500, -35.625] | 0/8 | 0.008 |


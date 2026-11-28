# Stopping ablation robustness (closed graph, B=40)

## Haiku, transfer: T=0.7, 3 repeats (per-review mean over repeats)

| arm | reviews | runs | recall | precision | f1 | included_count | charged_cost | stops rejected | repeat SD of recall |
|---|---|---|---|---|---|---|---|---|---|
| agent | 17 | 51 | 0.494 | 0.395 | 0.371 | 75.1 | 27.6 | 0.000 | 0.010 |
| no-stop | 17 | 51 | 0.567 | 0.354 | 0.395 | 101.6 | 39.8 | 2.7 | 0.009 |
| prompt-only | 16 | 48 | 0.590 | 0.349 | 0.397 | 111.2 | 39.4 | 0.000 | 0.022 |
| no-loop | 16 | 48 | 0.646 | 0.260 | 0.334 | 158.4 | 40.0 | 0.000 | 0.009 |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 17 | +0.073 | [+0.047, +0.100] | 15/1 | 0.001 |
| no-stop - agent | f1 | 17 | +0.024 | [-0.004, +0.059] | 9/8 | 1.000 |
| prompt-only - agent | recall | 16 | +0.102 | [+0.069, +0.136] | 14/1 | 0.001 |
| prompt-only - agent | f1 | 16 | +0.020 | [-0.017, +0.064] | 9/7 | 0.804 |
| no-stop - prompt-only | recall | 16 | -0.024 | [-0.040, -0.011] | 1/11 | 0.006 |
| no-stop - prompt-only | f1 | 16 | +0.006 | [-0.005, +0.019] | 8/8 | 1.000 |
| agent - no-loop | recall | 16 | -0.157 | [-0.214, -0.111] | 0/16 | 0.000 |
| agent - no-loop | f1 | 16 | +0.043 | [-0.022, +0.110] | 10/6 | 0.454 |
| no-stop - no-loop | recall | 16 | -0.079 | [-0.126, -0.046] | 1/15 | 0.001 |
| no-stop - no-loop | f1 | 16 | +0.069 | [+0.031, +0.114] | 15/1 | 0.001 |

### Haiku, transfer: T=0 (single run)

| arm | n | recall | f1 | included | spent | stops rejected |
|---|---|---|---|---|---|---|
| agent | 24 | 0.477 | 0.390 | 87.7 | 30.0 | 0.00 |
| no-stop | 24 | 0.527 | 0.386 | 106.1 | 39.8 | 2.83 |
| prompt-only | 16 | 0.585 | 0.403 | 112.2 | 39.2 | 0.00 |

| comparison | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| prompt-only - agent | recall | 16 | +0.064 | [+0.023, +0.107] | 12/3 | 0.035 |
| prompt-only - agent | f1 | 16 | -0.005 | [-0.053, +0.037] | 9/7 | 0.804 |
| no-stop - prompt-only | recall | 16 | -0.011 | [-0.044, +0.021] | 6/8 | 0.791 |
| no-stop - prompt-only | f1 | 16 | +0.002 | [-0.026, +0.031] | 8/8 | 1.000 |

## Haiku, eval: T=0.7, 3 repeats (per-review mean over repeats)

| arm | reviews | runs | recall | precision | f1 | included_count | charged_cost | stops rejected | repeat SD of recall |
|---|---|---|---|---|---|---|---|---|---|
| agent | 8 | 24 | 0.554 | 0.283 | 0.352 | 70.5 | 26.0 | 0.000 | 0.030 |
| no-stop | 8 | 24 | 0.600 | 0.245 | 0.336 | 88.3 | 39.8 | 2.9 | 0.010 |
| prompt-only | 8 | 24 | 0.637 | 0.234 | 0.328 | 98.3 | 39.6 | 0.000 | 0.019 |
| no-loop | 8 | 24 | 0.636 | 0.179 | 0.265 | 140.0 | 40.0 | 0.000 | 0.015 |

| comparison (B - A) | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| no-stop - agent | recall | 8 | +0.046 | [+0.022, +0.073] | 6/0 | 0.031 |
| no-stop - agent | f1 | 8 | -0.016 | [-0.034, +0.002] | 2/6 | 0.289 |
| prompt-only - agent | recall | 8 | +0.083 | [+0.027, +0.155] | 6/0 | 0.031 |
| prompt-only - agent | f1 | 8 | -0.024 | [-0.062, +0.004] | 3/5 | 0.727 |
| no-stop - prompt-only | recall | 8 | -0.037 | [-0.083, -0.004] | 1/5 | 0.219 |
| no-stop - prompt-only | f1 | 8 | +0.008 | [-0.014, +0.039] | 4/4 | 1.000 |
| agent - no-loop | recall | 8 | -0.082 | [-0.210, -0.003] | 1/4 | 0.375 |
| agent - no-loop | f1 | 8 | +0.087 | [+0.047, +0.131] | 8/0 | 0.008 |
| no-stop - no-loop | recall | 8 | -0.036 | [-0.139, +0.028] | 3/4 | 1.000 |
| no-stop - no-loop | f1 | 8 | +0.071 | [+0.038, +0.105] | 7/1 | 0.070 |

### Haiku, eval: T=0 (single run)

| arm | n | recall | f1 | included | spent | stops rejected |
|---|---|---|---|---|---|---|
| agent | 8 | 0.626 | 0.385 | 75.2 | 32.2 | 0.00 |
| no-stop | 8 | 0.639 | 0.377 | 80.6 | 39.8 | 2.50 |
| prompt-only | 8 | 0.662 | 0.330 | 102.9 | 39.6 | 0.00 |

| comparison | metric | n | diff | 95% CI | up/down | sign p |
|---|---|---|---|---|---|---|
| prompt-only - agent | recall | 8 | +0.036 | [-0.021, +0.087] | 5/2 | 0.453 |
| prompt-only - agent | f1 | 8 | -0.055 | [-0.083, -0.031] | 0/8 | 0.008 |
| no-stop - prompt-only | recall | 8 | -0.023 | [-0.077, +0.033] | 3/4 | 1.000 |
| no-stop - prompt-only | f1 | 8 | +0.047 | [+0.021, +0.076] | 7/1 | 0.070 |

